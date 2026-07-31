# utils/sync_service.py
import threading
from utils.db_factory import get_db, get_google_db, is_google_configured

from kivy.clock import Clock

class SyncService:
    """Service to handle background synchronization between local JSON storage and Google Sheets"""
    
    @staticmethod
    def is_cloud_ready():
        return is_google_configured()

    @staticmethod
    def sync_pending_bills():
        """Synchronize unsynced local bills to Google Sheets and pull sheet bills down"""
        local_db = get_db()
        local_db.data = local_db.load_data()
        
        google_db = get_google_db()
        if not google_db:
            return {
                "success": False,
                "message": "Offline / Google Sheets credentials not configured. Invoices saved locally.",
                "count": 0
            }

        try:
            if not google_db.authenticate():
                return {
                    "success": False,
                    "message": "Could not connect to Google Sheets. Invoices saved locally.",
                    "count": 0
                }
            
            # 1. PUSH: Push unsynced local bills to Google Sheets
            unsynced = local_db.get_unsynced_bills()
            synced_ids = []
            failed_count = 0

            for bill in unsynced:
                bill_id = bill.get("Bill ID")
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

            # 2. PULL: Fetch all bills from Google Sheets & import missing ones to local DB
            pulled_count = 0
            sheet_bills = google_db.get_user_bills()
            local_bills = local_db.get_user_bills()
            local_ids = {b.get("Bill ID") for b in local_bills if b.get("Bill ID")}
            local_numbers = {b.get("Bill Number") for b in local_bills if b.get("Bill Number")}

            for sb in sheet_bills:
                sb_id = sb.get("Bill ID")
                sb_num = sb.get("Bill Number")
                
                # If not present locally, add to local DB as synced=True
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
            print(f"Error during synchronization: {e}")
            return {
                "success": False,
                "message": f"Sync issue: {str(e)}. Data safe in local storage.",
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
