package com.vishwakarma.billing;

import android.content.Context;
import android.util.Base64;
import android.util.Log;

import org.json.JSONArray;
import org.json.JSONObject;

import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
import java.security.KeyFactory;
import java.security.PrivateKey;
import java.security.Signature;
import java.security.spec.PKCS8EncodedKeySpec;
import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.Locale;

public class GoogleSheetsSyncUtil {

    private static final String TAG = "GoogleSheetsSync";
    private static String cachedAccessToken = null;
    private static long tokenExpiryTime = 0;
    private static String cachedSpreadsheetId = null;

    public static JSONObject syncInvoice(Context context, JSONObject billObj) {
        JSONObject result = new JSONObject();
        try {
            // Check if user specified a Google Apps Script Web App URL
            String customUrl = billObj.optString("sheet_url", "").trim();
            if (!customUrl.isEmpty()) {
                return postToWebApp(customUrl, billObj);
            }

            String accessToken = getAccessToken(context);
            if (accessToken == null) {
                result.put("success", false);
                result.put("error", "Could not obtain OAuth2 token from credentials.json");
                return result;
            }

            String customSheetId = billObj.optString("sheet_id", "").trim();
            String spreadsheetId = !customSheetId.isEmpty() ? customSheetId : getOrCreateSpreadsheet(accessToken);
            
            if (spreadsheetId == null || spreadsheetId.isEmpty()) {
                result.put("success", false);
                result.put("error", "Could not locate or create Google Sheet 'V-Billings-DB'");
                return result;
            }

            boolean appended = appendBillRow(accessToken, spreadsheetId, billObj);
            result.put("success", appended);
            result.put("spreadsheet_id", spreadsheetId);
            if (!appended) {
                result.put("error", "Failed to append row to Google Sheet");
            }
            return result;
        } catch (Exception e) {
            Log.e(TAG, "Sync error: " + e.getMessage(), e);
            try {
                result.put("success", false);
                result.put("error", e.getMessage());
            } catch (Exception ignored) {}
            return result;
        }
    }

    private static JSONObject postToWebApp(String webAppUrl, JSONObject billObj) {
        JSONObject result = new JSONObject();
        try {
            URL url = new URL(webAppUrl);
            HttpURLConnection conn = (HttpURLConnection) url.openConnection();
            conn.setRequestMethod("POST");
            conn.setRequestProperty("Content-Type", "application/json");
            conn.setInstanceFollowRedirects(true);
            conn.setDoOutput(true);
            conn.setConnectTimeout(12000);
            conn.setReadTimeout(12000);

            OutputStream os = conn.getOutputStream();
            os.write(billObj.toString().getBytes(StandardCharsets.UTF_8));
            os.flush();
            os.close();

            int code = conn.getResponseCode();
            Log.d(TAG, "Web App Post response code: " + code);

            if (code == 302 || code == 301) {
                String redirectUrl = conn.getHeaderField("Location");
                if (redirectUrl != null && !redirectUrl.isEmpty()) {
                    URL redUrl = new URL(redirectUrl);
                    HttpURLConnection redConn = (HttpURLConnection) redUrl.openConnection();
                    redConn.setRequestMethod("GET");
                    redConn.setConnectTimeout(12000);
                    redConn.setReadTimeout(12000);
                    code = redConn.getResponseCode();
                    Log.d(TAG, "Followed redirect response code: " + code);
                }
            }

            if (code == 200 || code == 302 || code == 201) {
                result.put("success", true);
            } else {
                result.put("success", false);
                result.put("error", "Web App returned response code: " + code);
            }
            return result;
        } catch (Exception e) {
            Log.e(TAG, "Web App Post error: " + e.getMessage(), e);
            try {
                result.put("success", false);
                result.put("error", "Web App error: " + e.getMessage());
            } catch (Exception ignored) {}
            return result;
        }
    }

    private static String getAccessToken(Context context) {
        if (cachedAccessToken != null && System.currentTimeMillis() < tokenExpiryTime - 60000) {
            return cachedAccessToken;
        }

        try {
            InputStream is = context.getAssets().open("credentials.json");
            String jsonStr = readStreamToString(is);
            is.close();

            JSONObject creds = new JSONObject(jsonStr);
            String clientEmail = creds.getString("client_email");
            String privateKeyPem = creds.getString("private_key");

            long now = System.currentTimeMillis() / 1000;
            long exp = now + 3600;

            JSONObject header = new JSONObject();
            header.put("alg", "RS256");
            header.put("typ", "JWT");

            JSONObject payload = new JSONObject();
            payload.put("iss", clientEmail);
            payload.put("scope", "https://www.googleapis.com/auth/spreadsheets https://www.googleapis.com/auth/drive");
            payload.put("aud", "https://oauth2.googleapis.com/token");
            payload.put("exp", exp);
            payload.put("iat", now - 10); // 10s margin for minor clock skew

            String encodedHeader = base64UrlEncode(header.toString().getBytes(StandardCharsets.UTF_8));
            String encodedPayload = base64UrlEncode(payload.toString().getBytes(StandardCharsets.UTF_8));
            String jwtToSign = encodedHeader + "." + encodedPayload;

            PrivateKey privateKey = parsePrivateKey(privateKeyPem);
            Signature signature = Signature.getInstance("SHA256withRSA");
            signature.initSign(privateKey);
            signature.update(jwtToSign.getBytes(StandardCharsets.UTF_8));
            byte[] sigBytes = signature.sign();
            String encodedSig = base64UrlEncode(sigBytes);

            String assertion = jwtToSign + "." + encodedSig;

            String postData = "grant_type=" + URLEncoder.encode("urn:ietf:params:oauth:grant-type:jwt-bearer", "UTF-8")
                    + "&assertion=" + URLEncoder.encode(assertion, "UTF-8");

            URL url = new URL("https://oauth2.googleapis.com/token");
            HttpURLConnection conn = (HttpURLConnection) url.openConnection();
            conn.setRequestMethod("POST");
            conn.setRequestProperty("Content-Type", "application/x-www-form-urlencoded");
            conn.setDoOutput(true);
            conn.setConnectTimeout(10000);
            conn.setReadTimeout(10000);

            OutputStream os = conn.getOutputStream();
            os.write(postData.getBytes(StandardCharsets.UTF_8));
            os.flush();
            os.close();

            int code = conn.getResponseCode();
            if (code == 200) {
                String respStr = readStreamToString(conn.getInputStream());
                JSONObject tokenResp = new JSONObject(respStr);
                cachedAccessToken = tokenResp.getString("access_token");
                tokenExpiryTime = System.currentTimeMillis() + (tokenResp.optLong("expires_in", 3600) * 1000);
                return cachedAccessToken;
            } else {
                String errStr = readStreamToString(conn.getErrorStream());
                Log.e(TAG, "Token request failed (" + code + "): " + errStr);
            }

        } catch (Exception e) {
            Log.e(TAG, "Error getting access token: " + e.getMessage(), e);
        }
        return null;
    }

    private static PrivateKey parsePrivateKey(String pemKey) throws Exception {
        String cleanKey = pemKey.replace("-----BEGIN PRIVATE KEY-----", "")
                .replace("-----END PRIVATE KEY-----", "")
                .replaceAll("\\s+", "");
        byte[] decoded = Base64.decode(cleanKey, Base64.DEFAULT);
        PKCS8EncodedKeySpec spec = new PKCS8EncodedKeySpec(decoded);
        KeyFactory kf = KeyFactory.getInstance("RSA");
        return kf.generatePrivate(spec);
    }

    private static String getOrCreateSpreadsheet(String accessToken) {
        if (cachedSpreadsheetId != null) return cachedSpreadsheetId;

        try {
            // Search Drive API for spreadsheet named V-Billings-DB
            String query = URLEncoder.encode("name='V-Billings-DB' and trashed=false", "UTF-8");
            URL url = new URL("https://www.googleapis.com/drive/v3/files?q=" + query);
            HttpURLConnection conn = (HttpURLConnection) url.openConnection();
            conn.setRequestMethod("GET");
            conn.setRequestProperty("Authorization", "Bearer " + accessToken);
            conn.setConnectTimeout(10000);
            conn.setReadTimeout(10000);

            if (conn.getResponseCode() == 200) {
                String respStr = readStreamToString(conn.getInputStream());
                JSONObject resp = new JSONObject(respStr);
                JSONArray files = resp.optJSONArray("files");
                if (files != null && files.length() > 0) {
                    cachedSpreadsheetId = files.getJSONObject(0).getString("id");
                    return cachedSpreadsheetId;
                }
            }

            // Create new spreadsheet if not found
            URL createUrl = new URL("https://sheets.googleapis.com/v4/spreadsheets");
            HttpURLConnection createConn = (HttpURLConnection) createUrl.openConnection();
            createConn.setRequestMethod("POST");
            createConn.setRequestProperty("Authorization", "Bearer " + accessToken);
            createConn.setRequestProperty("Content-Type", "application/json");
            createConn.setDoOutput(true);
            createConn.setConnectTimeout(10000);
            createConn.setReadTimeout(10000);

            JSONObject sheetReq = new JSONObject();
            JSONObject props = new JSONObject();
            props.put("title", "V-Billings-DB");
            sheetReq.put("properties", props);

            OutputStream os = createConn.getOutputStream();
            os.write(sheetReq.toString().getBytes(StandardCharsets.UTF_8));
            os.flush();
            os.close();

            if (createConn.getResponseCode() == 200) {
                String respStr = readStreamToString(createConn.getInputStream());
                JSONObject resp = new JSONObject(respStr);
                cachedSpreadsheetId = resp.getString("spreadsheetId");

                // Initialize headers for Bills sheet
                setupBillsSheetHeader(accessToken, cachedSpreadsheetId);
                return cachedSpreadsheetId;
            }

        } catch (Exception e) {
            Log.e(TAG, "Error in getOrCreateSpreadsheet: " + e.getMessage(), e);
        }
        return null;
    }

    private static void setupBillsSheetHeader(String accessToken, String spreadsheetId) {
        try {
            URL url = new URL("https://sheets.googleapis.com/v4/spreadsheets/" + spreadsheetId + "/values/A1:K1?valueInputOption=USER_ENTERED");
            HttpURLConnection conn = (HttpURLConnection) url.openConnection();
            conn.setRequestMethod("PUT");
            conn.setRequestProperty("Authorization", "Bearer " + accessToken);
            conn.setRequestProperty("Content-Type", "application/json");
            conn.setDoOutput(true);

            JSONArray headers = new JSONArray();
            headers.put("Bill ID");
            headers.put("User Email");
            headers.put("Bill Number");
            headers.put("Client Name");
            headers.put("Client Phone");
            headers.put("Amount");
            headers.put("Notes");
            headers.put("Created Date");
            headers.put("Due Date");
            headers.put("Status");
            headers.put("Items JSON");

            JSONArray row = new JSONArray();
            row.put(headers);

            JSONObject body = new JSONObject();
            body.put("values", row);

            OutputStream os = conn.getOutputStream();
            os.write(body.toString().getBytes(StandardCharsets.UTF_8));
            os.flush();
            os.close();
            conn.getResponseCode();
        } catch (Exception e) {
            Log.e(TAG, "Error setting headers: " + e.getMessage());
        }
    }

    private static boolean appendBillRow(String accessToken, String spreadsheetId, JSONObject billObj) {
        try {
            String billId = billObj.optString("bill_id", "inv_" + System.currentTimeMillis());
            String userEmail = billObj.optString("user_email", "info@vishwakarmaenterprises.com");
            String billNumber = billObj.optString("b_num", "");
            String clientName = billObj.optString("c_name", "");
            String clientPhone = billObj.optString("c_phone", "");
            String amount = String.valueOf(billObj.optDouble("amount", 0));
            String notes = billObj.optString("notes", "");
            String createdDate = billObj.optString("date", new SimpleDateFormat("yyyy-MM-dd", Locale.US).format(new Date()));
            String itemsJson = billObj.has("items") ? billObj.getJSONArray("items").toString() : "[]";

            JSONArray rowVals = new JSONArray();
            rowVals.put(billId);
            rowVals.put(userEmail);
            rowVals.put(billNumber);
            rowVals.put(clientName);
            rowVals.put(clientPhone);
            rowVals.put(amount);
            rowVals.put(notes);
            rowVals.put(createdDate);
            rowVals.put(createdDate);
            rowVals.put("Active");
            rowVals.put(itemsJson);

            JSONArray rows = new JSONArray();
            rows.put(rowVals);

            JSONObject reqBody = new JSONObject();
            reqBody.put("values", rows);

            URL url = new URL("https://sheets.googleapis.com/v4/spreadsheets/" + spreadsheetId + "/values/A1:append?valueInputOption=USER_ENTERED");
            HttpURLConnection conn = (HttpURLConnection) url.openConnection();
            conn.setRequestMethod("POST");
            conn.setRequestProperty("Authorization", "Bearer " + accessToken);
            conn.setRequestProperty("Content-Type", "application/json");
            conn.setDoOutput(true);
            conn.setConnectTimeout(10000);
            conn.setReadTimeout(10000);

            OutputStream os = conn.getOutputStream();
            os.write(reqBody.toString().getBytes(StandardCharsets.UTF_8));
            os.flush();
            os.close();

            int code = conn.getResponseCode();
            Log.d(TAG, "Append response code: " + code);
            return (code == 200 || code == 201);
        } catch (Exception e) {
            Log.e(TAG, "Error appending bill: " + e.getMessage(), e);
            return false;
        }
    }

    private static String readStreamToString(InputStream is) {
        if (is == null) return "";
        try {
            ByteArrayOutputStream baos = new ByteArrayOutputStream();
            byte[] buffer = new byte[1024];
            int len;
            while ((len = is.read(buffer)) != -1) {
                baos.write(buffer, 0, len);
            }
            return baos.toString(StandardCharsets.UTF_8.name());
        } catch (Exception e) {
            return "";
        }
    }

    private static String base64UrlEncode(byte[] input) {
        return Base64.encodeToString(input, Base64.URL_SAFE | Base64.NO_PADDING | Base64.NO_WRAP);
    }
}
