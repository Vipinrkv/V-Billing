package com.vishwakarma.billing;

import android.app.DownloadManager;
import android.content.Context;
import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;
import android.os.Environment;
import android.os.ParcelFileDescriptor;
import android.print.PageRange;
import android.print.PrintAttributes;
import android.print.PrintDocumentAdapter;
import android.print.PrintDocumentInfo;
import android.print.PrintManager;
import android.webkit.CookieManager;
import android.webkit.DownloadListener;
import android.webkit.JavascriptInterface;
import android.webkit.ValueCallback;
import android.webkit.URLUtil;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.Toast;

import androidx.appcompat.app.AppCompatActivity;
import androidx.core.content.FileProvider;

import org.json.JSONObject;
import java.io.File;

public class MainActivity extends AppCompatActivity {

    private WebView webView;
    private ValueCallback<Uri[]> filePathCallback;
    private final static int FILECHOOSER_RESULTCODE = 1;
    
    // Portal URL - Native Offline Asset
    private static final String APP_URL = "file:///android_asset/index.html";

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_main);

        webView = findViewById(R.id.webView);

        // Configure WebView Settings
        WebSettings webSettings = webView.getSettings();
        webSettings.setJavaScriptEnabled(true);
        webSettings.setDomStorageEnabled(true);
        webSettings.setAllowFileAccess(true);
        webSettings.setAllowContentAccess(true);
        webSettings.setAllowFileAccessFromFileURLs(true);
        webSettings.setAllowUniversalAccessFromFileURLs(true);
        webSettings.setDatabaseEnabled(true);
        webSettings.setUseWideViewPort(true);
        webSettings.setLoadWithOverviewMode(true);
        webSettings.setBuiltInZoomControls(true);
        webSettings.setDisplayZoomControls(false);

        // Add JavaScript Interface for Native PDF / Print & Cloud Sync Features
        webView.addJavascriptInterface(new WebAppInterface(this), "AndroidPrint");

        webView.setWebViewClient(new WebViewClient() {
            @Override
            public boolean shouldOverrideUrlLoading(WebView view, String url) {
                if (url != null && (url.startsWith("whatsapp://") || url.startsWith("mailto:") || url.startsWith("tel:") || url.contains("api.whatsapp.com"))) {
                    try {
                        Intent intent = new Intent(Intent.ACTION_VIEW, Uri.parse(url));
                        startActivity(intent);
                        return true;
                    } catch (Exception e) {
                        Toast.makeText(MainActivity.this, "No application available to open link", Toast.LENGTH_SHORT).show();
                        return true;
                    }
                }
                return false;
            }

            @Override
            public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
                if (request != null && request.getUrl() != null) {
                    String url = request.getUrl().toString();
                    if (url.startsWith("whatsapp://") || url.startsWith("mailto:") || url.startsWith("tel:") || url.contains("api.whatsapp.com")) {
                        try {
                            Intent intent = new Intent(Intent.ACTION_VIEW, request.getUrl());
                            startActivity(intent);
                            return true;
                        } catch (Exception e) {
                            Toast.makeText(MainActivity.this, "No application available to open link", Toast.LENGTH_SHORT).show();
                            return true;
                        }
                    }
                }
                return false;
            }
        });
        
        webView.setWebChromeClient(new WebChromeClient() {
            // For Android 5.0+ File Chooser (Selecting Logo / Attachments)
            @Override
            public boolean onShowFileChooser(WebView webView, ValueCallback<Uri[]> filePathCallback, WebChromeClient.FileChooserParams fileChooserParams) {
                if (MainActivity.this.filePathCallback != null) {
                    MainActivity.this.filePathCallback.onReceiveValue(null);
                }
                MainActivity.this.filePathCallback = filePathCallback;

                Intent intent = fileChooserParams.createIntent();
                try {
                    startActivityForResult(intent, FILECHOOSER_RESULTCODE);
                } catch (Exception e) {
                    try {
                        Intent fallbackIntent = new Intent(Intent.ACTION_GET_CONTENT);
                        fallbackIntent.addCategory(Intent.CATEGORY_OPENABLE);
                        fallbackIntent.setType("image/*");
                        startActivityForResult(Intent.createChooser(fallbackIntent, "Select Logo Image"), FILECHOOSER_RESULTCODE);
                    } catch (Exception ex) {
                        MainActivity.this.filePathCallback = null;
                        Toast.makeText(MainActivity.this, "Cannot open file chooser: " + ex.getMessage(), Toast.LENGTH_LONG).show();
                        return false;
                    }
                }
                return true;
            }
        });

        // Handle File / PDF Downloads
        webView.setDownloadListener(new DownloadListener() {
            @Override
            public void onDownloadStart(String url, String userAgent, String contentDisposition, String mimeType, long contentLength) {
                try {
                    DownloadManager.Request request = new DownloadManager.Request(Uri.parse(url));
                    request.setMimeType(mimeType);

                    String cookies = CookieManager.getInstance().getCookie(url);
                    request.addRequestHeader("cookie", cookies);
                    request.addRequestHeader("User-Agent", userAgent);
                    request.setDescription("Downloading Vishwakarma Invoice...");
                    
                    String fileName = URLUtil.guessFileName(url, contentDisposition, mimeType);
                    if (!fileName.endsWith(".pdf")) {
                        fileName = "Invoice_" + System.currentTimeMillis() + ".pdf";
                    }

                    request.setTitle(fileName);
                    request.allowScanningByMediaScanner();
                    request.setNotificationVisibility(DownloadManager.Request.VISIBILITY_VISIBLE_NOTIFY_COMPLETED);
                    request.setDestinationInExternalPublicDir(Environment.DIRECTORY_DOWNLOADS, fileName);

                    DownloadManager dm = (DownloadManager) getSystemService(Context.DOWNLOAD_SERVICE);
                    if (dm != null) {
                        dm.enqueue(request);
                        Toast.makeText(MainActivity.this, "Downloading PDF: " + fileName, Toast.LENGTH_LONG).show();
                    }
                } catch (Exception e) {
                    Toast.makeText(MainActivity.this, "Download failed: " + e.getMessage(), Toast.LENGTH_SHORT).show();
                }
            }
        });

        // Load App URL
        webView.loadUrl(APP_URL);
    }

    @Override
    protected void onActivityResult(int requestCode, int resultCode, Intent data) {
        if (requestCode == FILECHOOSER_RESULTCODE) {
            if (filePathCallback == null) return;
            filePathCallback.onReceiveValue(WebChromeClient.FileChooserParams.parseResult(resultCode, data));
            filePathCallback = null;
        } else {
            super.onActivityResult(requestCode, resultCode, data);
        }
    }

    @Override
    public void onBackPressed() {
        if (webView != null && webView.canGoBack()) {
            webView.goBack();
        } else {
            super.onBackPressed();
        }
    }

    // Native JavaScript Interface Class
    public class WebAppInterface {
        Context mContext;

        WebAppInterface(Context c) {
            mContext = c;
        }

        @JavascriptInterface
        public void printInvoice(String docName) {
            runOnUiThread(() -> {
                try {
                    PrintManager printManager = (PrintManager) getSystemService(Context.PRINT_SERVICE);
                    String jobName = (docName != null && !docName.isEmpty()) ? docName : "Vishwakarma_Invoice_" + System.currentTimeMillis();
                    PrintDocumentAdapter printAdapter = webView.createPrintDocumentAdapter(jobName);
                    if (printManager != null) {
                        printManager.print(jobName, printAdapter, new PrintAttributes.Builder().build());
                    }
                } catch (Exception e) {
                    Toast.makeText(mContext, "Print Error: " + e.getMessage(), Toast.LENGTH_LONG).show();
                }
            });
        }

        @JavascriptInterface
        public void shareInvoicePdf(String billJsonStr, String settingsJsonStr) {
            runOnUiThread(() -> {
                try {
                    File cacheDir = new File(mContext.getCacheDir(), "invoices");
                    if (!cacheDir.exists()) cacheDir.mkdirs();

                    JSONObject billObj = new JSONObject(billJsonStr);
                    JSONObject settingsObj = (settingsJsonStr != null && !settingsJsonStr.isEmpty()) 
                            ? new JSONObject(settingsJsonStr) 
                            : new JSONObject();

                    String bNum = billObj.optString("b_num", "INV_" + System.currentTimeMillis());
                    String cName = billObj.optString("c_name", "");
                    String amount = billObj.optString("amount", "0");
                    String safeFileName = bNum.replaceAll("[^a-zA-Z0-9_-]", "_");
                    File pdfFile = new File(cacheDir, safeFileName + ".pdf");

                    File generatedFile = InvoicePdfGenerator.generatePdf(pdfFile, billObj, settingsObj);
                    if (generatedFile != null && generatedFile.exists()) {
                        String textSummary = "🧾 Invoice " + bNum + " for " + cName + " (Total: ₹" + amount + ")\nThank you for your business!";
                        sharePdfFile(generatedFile, textSummary);
                    } else {
                        Toast.makeText(mContext, "Could not generate PDF invoice", Toast.LENGTH_SHORT).show();
                    }
                } catch (Exception e) {
                    Toast.makeText(mContext, "Share Error: " + e.getMessage(), Toast.LENGTH_LONG).show();
                }
            });
        }

        private void sharePdfFile(File pdfFile, String textSummary) {
            try {
                Uri contentUri = FileProvider.getUriForFile(mContext, "com.vishwakarma.billing.fileprovider", pdfFile);
                Intent shareIntent = new Intent(Intent.ACTION_SEND);
                shareIntent.setType("application/pdf");
                shareIntent.putExtra(Intent.EXTRA_STREAM, contentUri);
                if (textSummary != null && !textSummary.isEmpty()) {
                    shareIntent.putExtra(Intent.EXTRA_TEXT, textSummary);
                    shareIntent.putExtra(Intent.EXTRA_SUBJECT, "Invoice PDF - " + pdfFile.getName());
                }
                shareIntent.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
                mContext.startActivity(Intent.createChooser(shareIntent, "Share Invoice PDF via..."));
            } catch (Exception e) {
                Toast.makeText(mContext, "Sharing error: " + e.getMessage(), Toast.LENGTH_LONG).show();
            }
        }

        @JavascriptInterface
        public void syncToCloud(String billJsonStr, String callbackFn) {
            new Thread(() -> {
                try {
                    JSONObject billObj = new JSONObject(billJsonStr);
                    JSONObject res = GoogleSheetsSyncUtil.syncInvoice(MainActivity.this, billObj);
                    String billId = billObj.optString("bill_id", "");
                    boolean success = res.optBoolean("success", false);
                    String errorMsg = res.optString("error", "");
                    
                    runOnUiThread(() -> {
                        if (webView != null) {
                            String escapedErr = errorMsg.replace("'", "\\'");
                            webView.evaluateJavascript("if (typeof " + callbackFn + " === 'function') { " + callbackFn + "(" + success + ", '" + billId + "', '" + escapedErr + "'); }", null);
                        }
                    });
                } catch (Exception e) {
                    e.printStackTrace();
                }
            }).start();
        }
    }
}

