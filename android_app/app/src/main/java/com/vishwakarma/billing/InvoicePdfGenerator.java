package com.vishwakarma.billing;

import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.Paint;
import android.graphics.Rect;
import android.graphics.RectF;
import android.graphics.Typeface;
import android.graphics.pdf.PdfDocument;
import android.util.Base64;
import android.util.Log;

import org.json.JSONArray;
import org.json.JSONObject;

import java.io.File;
import java.io.FileOutputStream;
import java.text.NumberFormat;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

public class InvoicePdfGenerator {

    private static final String TAG = "InvoicePdfGenerator";
    private static final int PAGE_WIDTH = 595;  // A4 width in points
    private static final int PAGE_HEIGHT = 842; // A4 height in points
    private static final int MARGIN = 25;

    public static File generatePdf(File outputFile, JSONObject billObj, JSONObject settingsObj) {
        PdfDocument document = new PdfDocument();
        try {
            int pageNumber = 1;
            PdfDocument.PageInfo pageInfo = new PdfDocument.PageInfo.Builder(PAGE_WIDTH, PAGE_HEIGHT, pageNumber).create();
            PdfDocument.Page page = document.startPage(pageInfo);
            Canvas canvas = page.getCanvas();

            // Setup Paints
            Paint paintText = new Paint(Paint.ANTI_ALIAS_FLAG);
            paintText.setColor(Color.BLACK);

            Paint paintBorder = new Paint(Paint.ANTI_ALIAS_FLAG);
            paintBorder.setColor(Color.BLACK);
            paintBorder.setStyle(Paint.Style.STROKE);
            paintBorder.setStrokeWidth(1.2f);

            Paint paintFillHeader = new Paint(Paint.ANTI_ALIAS_FLAG);
            paintFillHeader.setColor(Color.parseColor("#F5F5F5"));
            paintFillHeader.setStyle(Paint.Style.FILL);

            // Extract Settings
            String businessName = settingsObj.optString("business_name", "Vishwakarma Enterprises");
            String proprietor = settingsObj.optString("proprietor", "Ramkishor Vishwakarma");
            String contacts = settingsObj.optString("contacts", "9096656918 / 9075930480");
            String tagline1 = settingsObj.optString("tagline1", "Specialist in : Wooden Furnitures");
            String tagline2 = settingsObj.optString("tagline2", "All Types of Beds & TV ShowCase & Wardrobe & Wooden Doors & Office Table & ETC.");
            String address = settingsObj.optString("address", "Sr. No. 48/13/3, Shrinagar, Opp. Sajangad Transformer, Rahatani Road, Rahatani, Pune - 411017");
            String topMantra = settingsObj.optString("top_mantra", "|| Shree Ganeshay Namaha ||");
            String logoData = settingsObj.optString("logo_url", "");

            // Extract Bill Details
            String bNum = billObj.optString("b_num", "INV");
            String cName = billObj.optString("c_name", "Valued Customer");
            String cPhone = billObj.optString("c_phone", "N/A");
            String date = billObj.optString("date", "");
            double totalAmount = billObj.optDouble("amount", 0.0);
            
            // Parse Subtractive Rows (Advance / Deductions)
            class SubRow {
                String label;
                double amount;
                SubRow(String l, double a) { this.label = l; this.amount = a; }
            }
            List<SubRow> subtractiveList = new ArrayList<>();
            JSONArray subRowsArr = billObj.optJSONArray("subtractive_rows");
            if (subRowsArr != null && subRowsArr.length() > 0) {
                for (int i = 0; i < subRowsArr.length(); i++) {
                    JSONObject sObj = subRowsArr.optJSONObject(i);
                    if (sObj != null) {
                        double amt = sObj.optDouble("amount", 0.0);
                        String lbl = sObj.optString("label", "Advance Paid").trim();
                        if (lbl.isEmpty()) lbl = "Advance Paid";
                        if (amt > 0) {
                            subtractiveList.add(new SubRow(lbl, amt));
                        }
                    }
                }
            } else {
                double legacyAmt = billObj.optDouble("subtractive_amount", 0.0);
                String legacyLbl = billObj.optString("subtractive_label", "Advance Paid").trim();
                if (legacyLbl.isEmpty()) legacyLbl = "Advance Paid";
                if (legacyAmt > 0) {
                    subtractiveList.add(new SubRow(legacyLbl, legacyAmt));
                }
            }

            double totalSubtractive = 0.0;
            for (SubRow sr : subtractiveList) {
                totalSubtractive += sr.amount;
            }

            JSONArray itemsArray = billObj.optJSONArray("items");

            int currentY = MARGIN;

            // 1. Draw Header Box
            int headerHeight = 95;
            canvas.drawRect(MARGIN, currentY, PAGE_WIDTH - MARGIN, currentY + headerHeight, paintBorder);
            canvas.drawLine(135, currentY, 135, currentY + headerHeight, paintBorder);
            canvas.drawLine(445, currentY, 445, currentY + headerHeight, paintBorder);

            // Left Logo Box (x: 25..135)
            Bitmap logoBitmap = parseBase64Bitmap(logoData);
            if (logoBitmap != null) {
                Rect srcRect = new Rect(0, 0, logoBitmap.getWidth(), logoBitmap.getHeight());
                RectF dstRect = new RectF(45, currentY + 12, 115, currentY + 82);
                canvas.drawBitmap(logoBitmap, srcRect, dstRect, null);
            } else {
                // Default Circular "VE" Logo
                Paint paintCircle = new Paint(Paint.ANTI_ALIAS_FLAG);
                paintCircle.setColor(Color.BLACK);
                paintCircle.setStyle(Paint.Style.STROKE);
                paintCircle.setStrokeWidth(1.5f);
                canvas.drawCircle(80, currentY + 47, 32, paintCircle);
                canvas.drawCircle(80, currentY + 47, 27, paintCircle);

                paintText.setTypeface(Typeface.create(Typeface.SERIF, Typeface.BOLD));
                paintText.setTextSize(20);
                paintText.setTextAlign(Paint.Align.CENTER);
                canvas.drawText("VE", 80, currentY + 54, paintText);
            }

            // Center Header Details (x: 135..445)
            int midX = 290;
            paintText.setTypeface(Typeface.create(Typeface.DEFAULT, Typeface.BOLD));
            paintText.setTextSize(8);
            paintText.setTextAlign(Paint.Align.CENTER);
            canvas.drawText(topMantra, midX, currentY + 14, paintText);

            paintText.setTextSize(16);
            canvas.drawText(businessName, midX, currentY + 34, paintText);

            paintText.setTextSize(8.5f);
            canvas.drawText(tagline1, midX, currentY + 48, paintText);

            paintText.setTypeface(Typeface.create(Typeface.DEFAULT, Typeface.NORMAL));
            paintText.setTextSize(7);
            canvas.drawText(truncateText(tagline2, paintText, 300), midX, currentY + 62, paintText);

            paintText.setTextSize(6.5f);
            canvas.drawText(truncateText(address, paintText, 300), midX, currentY + 76, paintText);

            // Right Contact Details (x: 445..570)
            int rightX = 507;
            paintText.setTypeface(Typeface.create(Typeface.DEFAULT, Typeface.BOLD));
            paintText.setTextSize(8.5f);
            paintText.setTextAlign(Paint.Align.CENTER);

            String[] propLines = proprietor.split("\n");
            int pY = currentY + 22;
            for (String line : propLines) {
                canvas.drawText(line.trim(), rightX, pY, paintText);
                pY += 12;
            }

            pY += 4;
            String[] phoneLines = contacts.split("\n");
            for (String line : phoneLines) {
                canvas.drawText(line.trim(), rightX, pY, paintText);
                pY += 12;
            }

            currentY += headerHeight + 8;

            // 2. Customer Details Box
            int custBoxHeight = 44;
            canvas.drawRect(MARGIN, currentY, PAGE_WIDTH - MARGIN, currentY + custBoxHeight, paintBorder);

            paintText.setTypeface(Typeface.create(Typeface.DEFAULT, Typeface.NORMAL));
            paintText.setTextSize(9.5f);
            paintText.setTextAlign(Paint.Align.LEFT);

            canvas.drawText("Customer's Name: " + cName, MARGIN + 10, currentY + 18, paintText);
            canvas.drawText("Contact No: " + cPhone, MARGIN + 10, currentY + 34, paintText);

            canvas.drawText("Invoice No: " + bNum, 360, currentY + 18, paintText);
            canvas.drawText("Date: " + date, 360, currentY + 34, paintText);

            currentY += custBoxHeight + 8;

            // 3. Items Table Setup
            int col0X = MARGIN;        // 25
            int col1X = 65;            // Sr. No. width 40
            int col2X = 265;           // Description width 200
            int col3X = 465;           // Remark width 200
            int col4X = PAGE_WIDTH - MARGIN; // Price width 80 (570)

            int rowHeight = 20;

            // Draw Table Header
            drawTableHeader(canvas, currentY, rowHeight, col0X, col1X, col2X, col3X, col4X, paintFillHeader, paintBorder, paintText);
            currentY += rowHeight;

            // Render Table Rows & Track Subtotal
            double itemsSubtotal = 0.0;

            if (itemsArray != null) {
                for (int i = 0; i < itemsArray.length(); i++) {
                    JSONObject item = itemsArray.getJSONObject(i);
                    String desc = item.optString("description", item.optString("category", "Item"));
                    String remark = item.optString("remark", "-");
                    double price = item.optDouble("price", item.optDouble("amount", 0.0));
                    itemsSubtotal += price;

                    // Check page overflow
                    if (currentY + rowHeight + 80 > PAGE_HEIGHT - MARGIN) {
                        // Finish current page and start a new one
                        document.finishPage(page);
                        pageNumber++;
                        pageInfo = new PdfDocument.PageInfo.Builder(PAGE_WIDTH, PAGE_HEIGHT, pageNumber).create();
                        page = document.startPage(pageInfo);
                        canvas = page.getCanvas();

                        currentY = MARGIN + 10;
                        drawTableHeader(canvas, currentY, rowHeight, col0X, col1X, col2X, col3X, col4X, fillHeader(paintFillHeader), paintBorder, paintText);
                        currentY += rowHeight;
                    }

                    // Draw Row Background & Grid
                    canvas.drawRect(col0X, currentY, col4X, currentY + rowHeight, paintBorder);
                    canvas.drawLine(col1X, currentY, col1X, currentY + rowHeight, paintBorder);
                    canvas.drawLine(col2X, currentY, col2X, currentY + rowHeight, paintBorder);
                    canvas.drawLine(col3X, currentY, col3X, currentY + rowHeight, paintBorder);

                    paintText.setTypeface(Typeface.create(Typeface.DEFAULT, Typeface.NORMAL));
                    paintText.setTextSize(9);

                    // Sr No
                    paintText.setTextAlign(Paint.Align.CENTER);
                    canvas.drawText(String.valueOf(i + 1), (col0X + col1X) / 2, currentY + 14, paintText);

                    // Description
                    paintText.setTextAlign(Paint.Align.LEFT);
                    canvas.drawText(truncateText(desc, paintText, col2X - col1X - 10), col1X + 6, currentY + 14, paintText);

                    // Remark
                    paintText.setTextAlign(Paint.Align.CENTER);
                    canvas.drawText(truncateText(remark, paintText, col3X - col2X - 10), (col2X + col3X) / 2, currentY + 14, paintText);

                    // Price
                    paintText.setTextAlign(Paint.Align.RIGHT);
                    String priceStr = String.format(Locale.US, "%.2f", price);
                    canvas.drawText(priceStr, col4X - 8, currentY + 14, paintText);

                    currentY += rowHeight;
                }
            }

            // Total Section (Subtotal, Subtractive Rows, and Final Total)
            if (!subtractiveList.isEmpty()) {
                // 1. Sub Total Row
                canvas.drawRect(col0X, currentY, col4X, currentY + rowHeight, paintBorder);
                canvas.drawLine(col3X, currentY, col3X, currentY + rowHeight, paintBorder);

                paintText.setTypeface(Typeface.create(Typeface.DEFAULT, Typeface.BOLD));
                paintText.setTextSize(9.5f);
                paintText.setTextAlign(Paint.Align.RIGHT);
                canvas.drawText("SUB TOTAL (In INR)  ", col3X - 10, currentY + 14, paintText);
                canvas.drawText(String.format(Locale.US, "₹ %,.2f", itemsSubtotal), col4X - 8, currentY + 14, paintText);
                currentY += rowHeight;

                // 2. Subtractive Rows
                for (SubRow sr : subtractiveList) {
                    canvas.drawRect(col0X, currentY, col4X, currentY + rowHeight, paintBorder);
                    canvas.drawLine(col3X, currentY, col3X, currentY + rowHeight, paintBorder);
                    canvas.drawText("Less: " + sr.label + "  ", col3X - 10, currentY + 14, paintText);
                    canvas.drawText(String.format(Locale.US, "- ₹ %,.2f", sr.amount), col4X - 8, currentY + 14, paintText);
                    currentY += rowHeight;
                }

                // 3. Final Net Total Row
                double finalTotal = Math.max(0, itemsSubtotal - totalSubtractive);
                canvas.drawRect(col0X, currentY, col4X, currentY + rowHeight, paintBorder);
                canvas.drawLine(col3X, currentY, col3X, currentY + rowHeight, paintBorder);
                paintText.setTextSize(10f);
                canvas.drawText("FINAL TOTAL (In INR)  ", col3X - 10, currentY + 14, paintText);
                canvas.drawText(String.format(Locale.US, "₹ %,.2f", finalTotal), col4X - 8, currentY + 14, paintText);
                currentY += rowHeight + 12;
            } else {
                // Standard Single Total Row
                canvas.drawRect(col0X, currentY, col4X, currentY + rowHeight, paintBorder);
                canvas.drawLine(col3X, currentY, col3X, currentY + rowHeight, paintBorder);

                paintText.setTypeface(Typeface.create(Typeface.DEFAULT, Typeface.BOLD));
                paintText.setTextSize(10f);
                paintText.setTextAlign(Paint.Align.RIGHT);
                canvas.drawText("TOTAL (In INR)  ", col3X - 10, currentY + 14, paintText);
                double printTotal = totalAmount > 0 ? totalAmount : itemsSubtotal;
                canvas.drawText(String.format(Locale.US, "₹ %,.2f", printTotal), col4X - 8, currentY + 14, paintText);
                currentY += rowHeight + 12;
            }

            // 4. Footer Signatures Box
            int footerHeight = 45;
            if (currentY + footerHeight > PAGE_HEIGHT - MARGIN) {
                document.finishPage(page);
                pageNumber++;
                pageInfo = new PdfDocument.PageInfo.Builder(PAGE_WIDTH, PAGE_HEIGHT, pageNumber).create();
                page = document.startPage(pageInfo);
                canvas = page.getCanvas();
                currentY = MARGIN + 20;
            }

            canvas.drawRect(MARGIN, currentY, PAGE_WIDTH - MARGIN, currentY + footerHeight, paintBorder);

            paintText.setTypeface(Typeface.create(Typeface.DEFAULT, Typeface.BOLD));
            paintText.setTextSize(9.5f);

            // Left
            paintText.setTextAlign(Paint.Align.LEFT);
            canvas.drawText("Customer's Signature", MARGIN + 12, currentY + 27, paintText);

            // Right
            paintText.setTextAlign(Paint.Align.RIGHT);
            canvas.drawText("For " + businessName, PAGE_WIDTH - MARGIN - 12, currentY + 27, paintText);

            document.finishPage(page);

            // Write PDF to disk
            FileOutputStream fos = new FileOutputStream(outputFile);
            document.writeTo(fos);
            fos.close();

            Log.i(TAG, "Generated vector PDF at: " + outputFile.getAbsolutePath());
            return outputFile;
        } catch (Exception e) {
            Log.e(TAG, "Error generating PDF: " + e.getMessage(), e);
            return null;
        } finally {
            document.close();
        }
    }

    private static void drawTableHeader(Canvas canvas, int y, int height, int c0, int c1, int c2, int c3, int c4, Paint fill, Paint border, Paint text) {
        canvas.drawRect(c0, y, c4, y + height, fill);
        canvas.drawRect(c0, y, c4, y + height, border);
        canvas.drawLine(c1, y, c1, y + height, border);
        canvas.drawLine(c2, y, c2, y + height, border);
        canvas.drawLine(c3, y, c3, y + height, border);

        text.setTypeface(Typeface.create(Typeface.DEFAULT, Typeface.BOLD));
        text.setTextSize(9.5f);

        text.setTextAlign(Paint.Align.CENTER);
        canvas.drawText("Sr. No.", (c0 + c1) / 2, y + 14, text);
        canvas.drawText("Description", (c1 + c2) / 2, y + 14, text);
        canvas.drawText("Remark", (c2 + c3) / 2, y + 14, text);

        text.setTextAlign(Paint.Align.RIGHT);
        canvas.drawText("Price (₹) ", c4 - 8, y + 14, text);
    }

    private static Paint fillHeader(Paint p) {
        p.setColor(Color.parseColor("#F5F5F5"));
        p.setStyle(Paint.Style.FILL);
        return p;
    }

    private static String truncateText(String text, Paint paint, float maxWidth) {
        if (text == null) return "";
        if (paint.measureText(text) <= maxWidth) return text;

        String ellipsis = "...";
        float ellipsisWidth = paint.measureText(ellipsis);

        for (int i = text.length() - 1; i > 0; i--) {
            String sub = text.substring(0, i);
            if (paint.measureText(sub) + ellipsisWidth <= maxWidth) {
                return sub + ellipsis;
            }
        }
        return text;
    }

    private static Bitmap parseBase64Bitmap(String data) {
        if (data == null || !data.contains(",")) return null;
        try {
            String base64Str = data.substring(data.indexOf(",") + 1);
            byte[] decodedBytes = Base64.decode(base64Str, Base64.DEFAULT);
            return BitmapFactory.decodeByteArray(decodedBytes, 0, decodedBytes.length);
        } catch (Exception e) {
            return null;
        }
    }
}
