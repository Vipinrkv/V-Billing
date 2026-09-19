# utils/sync_service.py
import os
import json
import threading
import requests
from utils.db_factory import get_db, get_google_db, is_google_configured

from kivy.clock import Clock

# Auto-fix invalid system CA bundle path on Windows
for ca_var in ['CURL_CA_BUNDLE', 'REQUESTS_CA_BUNDLE', 'SSL_CERT_FILE']:
    val = os.environ.get(ca_var)
    if val and not os.path.exists(val):
        os.environ.pop(ca_var, None)

class SyncService:
    """Service to handle background synchronization between local JSON storage and Google Sheets"""
    
    @staticmethod
    def is_cloud_ready():
        return is_google_configured()

    @staticmethod
    def sync_pending_bills():
        """Synchronize unsynced local bills to Google Sheets (via Service Account or Web App URL)"""
        local_db = get_db()
        local_db.data = local_db.load_data()
        cfg = local_db.get_settings()
        sheet_url = (cfg.get("sheet_url") or "").strip()
        sheet_id = (cfg.get("sheet_id") or "").strip()
        
        unsynced = local_db.get_unsynced_bills()
        synced_ids = []
        failed_count = 0

        # Method A: Google Apps Script Web App URL Sync
        if sheet_url:
            user_email = (cfg.get("user_email") or "info@vishwakarmaenterprises.com").strip()
            business_name = (cfg.get("business_name") or "Vishwakarma Enterprises").strip()

            for bill in unsynced:
                bill_id = bill.get("Bill ID")
                b_num = bill.get("Bill Number", "")
                c_name = bill.get("Client Name", "")
                c_phone = bill.get("Client Email") or bill.get("Client Contact/Email", "")
                amount = float(bill.get("Amount", 0))
                notes = bill.get("Description", "")
                date_str = bill.get("Created Date", "")[:10]
                items_raw = bill.get("Items JSON", "[]")
                
                try:
                    items = json.loads(items_raw) if isinstance(items_raw, str) else items_raw
                except Exception:
                    items = []

                sub_rows = bill.get("subtractive_rows") or []
                sub_amt = float(bill.get("subtractive_amount", 0) or 0)
                sub_lbl = str(bill.get("subtractive_label", "") or "")

                payload = {
                    "action": "push",
                    "user_email": user_email,
                    "business_name": business_name,
                    "bill_id": bill_id,
                    "b_num": b_num,
                    "c_name": c_name,
                    "c_phone": c_phone,
                    "amount": amount,
                    "notes": notes,
                    "date": date_str,
                    "items": items,
                    "subtractive_rows": sub_rows,
                    "subtractive_amount": sub_amt,
                    "subtractive_label": sub_lbl,
                    "sheet_id": sheet_id,
                    "sheet_url": sheet_url
                }

                try:
                    res = requests.post(sheet_url, json=payload, timeout=12)
                    if res.status_code in [200, 201, 302]:
                        synced_ids.append(bill_id)
                    else:
                        failed_count += 1
                except Exception as post_err:
                    print(f"Error posting bill {bill_id} to Web App: {post_err}")
                    failed_count += 1

            if synced_ids:
                local_db.mark_as_synced(synced_ids)

            # PULL: Fetch user bills from Web App URL
            pulled_count = 0
            try:
                fetch_res = requests.post(sheet_url, json={"action": "fetch", "user_email": user_email}, timeout=12)
                if fetch_res.status_code in [200, 201, 302]:
                    fetch_data = fetch_res.json()
                    sheet_bills = fetch_data.get("bills", []) if isinstance(fetch_data, dict) else []
                    local_bills = local_db.get_user_bills()
                    local_ids = {b.get("Bill ID") for b in local_bills if b.get("Bill ID")}
                    local_numbers = {b.get("Bill Number") for b in local_bills if b.get("Bill Number")}

                    for sb in sheet_bills:
                        sb_id = sb.get("Bill ID") or sb.get("Bill Number")
                        sb_num = sb.get("Bill Number") or sb.get("Bill ID")

                        if (sb_id and sb_id not in local_ids) and (sb_num and sb_num not in local_numbers):
                            raw_sub = sb.get("Subtractive Rows JSON") or sb.get("subtractive_rows")
                            sub_rows_pulled = []
                            if raw_sub:
                                try:
                                    sub_rows_pulled = json.loads(raw_sub) if isinstance(raw_sub, str) else raw_sub
                                except Exception:
                                    sub_rows_pulled = []

                            local_db.add_bill(
                                bill_id=sb_id,
                                user_email=sb.get("User Email", user_email),
                                bill_number=sb_num,
                                client_name=sb.get("Client Name", "Customer"),
                                client_email=sb.get("Client Email", ""),
                                amount=sb.get("Amount", 0),
                                description=sb.get("Description", ""),
                                due_date=sb.get("Due Date", ""),
                                items_json=sb.get("Items JSON", "[]"),
                                synced=True,
                                subtractive_label=sb.get("subtractive_label", ""),
                                subtractive_amount=float(sb.get("subtractive_amount", 0) or 0),
                                subtractive_rows=sub_rows_pulled
                            )
                            pulled_count += 1
            except Exception as pull_err:
                print(f"Error pulling bills from Web App: {pull_err}")

            total_synced = len(synced_ids)
            msg_parts = []
            if total_synced > 0:
                msg_parts.append(f"Uploaded {total_synced} invoice(s).")
            if pulled_count > 0:
                msg_parts.append(f"Fetched {pulled_count} invoice(s) from sheet.")
            if not msg_parts:
                msg = "All invoices are fully in sync with Google Sheets."
            else:
                msg = " ".join(msg_parts)

            if failed_count > 0:
                msg += f" ({failed_count} failed)"

            return {
                "success": True,
                "message": msg,
                "count": total_synced + pulled_count
            }

        # Method B: Direct Google Sheets API via Service Account credentials.json
        google_db = get_google_db()
        if google_db and google_db.authenticate():
            try:
                for bill in unsynced:
                    bill_id = bill.get("Bill ID")
                    if bill_id in synced_ids:
                        continue
                    
                    user_email = bill.get("User Email", "info@vishwakarmaenterprises.com")
                    bill_number = bill.get("Bill Number")
                    client_name = bill.get("Client Name")
                    client_email = bill.get("Client Email") or bill.get("Client Contact/Email", "")
                    amount = bill.get("Amount", "0")
                    description = bill.get("Description", "")
                    due_date = bill.get("Due Date", "")
                    items_json = bill.get("Items JSON", "[]")

                    success = google_db.add_bill(
                        bill_id=bill_id,
                        user_email=user_email,
                        bill_number=bill_number,
                        client_name=client_name,
                        client_email=client_email,
                        amount=amount,
                        description=description,
                        due_date=due_date,
                        items_json=items_json
                    )

                    if success:
                        synced_ids.append(bill_id)
                    else:
                        failed_count += 1

                if synced_ids:
                    local_db.mark_as_synced(synced_ids)

                # Pull missing bills from Google Sheets
                pulled_count = 0
                sheet_bills = google_db.get_user_bills()
                local_bills = local_db.get_user_bills()
                local_ids = {b.get("Bill ID") for b in local_bills if b.get("Bill ID")}
                local_numbers = {b.get("Bill Number") for b in local_bills if b.get("Bill Number")}

                for sb in sheet_bills:
                    sb_id = sb.get("Bill ID")
                    sb_num = sb.get("Bill Number")
                    
                    if (sb_id and sb_id not in local_ids) and (sb_num and sb_num not in local_numbers):
                        local_db.add_bill(
                            bill_id=sb_id or sb_num,
                            user_email=sb.get("User Email", "info@vishwakarmaenterprises.com"),
                            bill_number=sb_num or sb_id,
                            client_name=sb.get("Client Name", "Customer"),
                            client_email=sb.get("Client Email") or sb.get("Client Contact/Email", ""),
                            amount=sb.get("Amount", 0),
                            description=sb.get("Description", ""),
                            due_date=sb.get("Due Date", ""),
                            items_json=sb.get("Items JSON", "[]"),
                            synced=True
                        )
                        pulled_count += 1

                total_synced = len(synced_ids)
                msg_parts = []
                if total_synced > 0:
                    msg_parts.append(f"Uploaded {total_synced} invoice(s) to cloud.")
                if pulled_count > 0:
                    msg_parts.append(f"Imported {pulled_count} invoice(s) from cloud sheet.")
                if not msg_parts:
                    msg = "All invoices are fully in sync with Google Sheets."
                else:
                    msg = " ".join(msg_parts)

                if failed_count > 0:
                    msg += f" ({failed_count} failed to upload)"

                return {
                    "success": True,
                    "message": msg,
                    "count": total_synced + pulled_count
                }
            except Exception as e:
                print(f"Error during service account sync: {e}")

        # If sync couldn't complete via Web App URL or Service Account
        if not is_google_configured():
            return {
                "success": False,
                "message": "Cloud sync credentials not set. Enter Google Apps Script Web App URL in Settings or provide credentials.json.",
                "count": 0
            }
        else:
            return {
                "success": False,
                "message": "Service Account key in credentials.json is invalid/expired. Please update credentials.json or enter Google Apps Script Web App URL in Settings.",
                "count": 0
            }

    @staticmethod
    def sync_in_background(on_complete=None):
        """Execute sync in a non-blocking background thread and safely invoke callback on main thread"""
        def worker():
            res = SyncService.sync_pending_bills()
            if on_complete:
                def safe_callback(dt):
                    try:
                        on_complete(res)
                    except Exception as cb_err:
                        print(f"Error executing sync completion callback: {cb_err}")
                Clock.schedule_once(safe_callback, 0)

        thread = threading.Thread(target=worker, daemon=True)
        thread.start()
        return thread
