package com.fxdilo.app;

import android.app.Activity;
import android.content.Intent;
import android.graphics.Color;
import android.net.Uri;
import android.os.Bundle;
import android.webkit.WebResourceError;
import android.webkit.WebResourceRequest;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;

public class MainActivity extends Activity {
    private static final String OFFLINE_HTML =
        "<html><body style='background:#0b0f14;color:#e6edf3;font-family:sans-serif;"
        + "display:flex;align-items:center;justify-content:center;height:100vh;margin:0;text-align:center'>"
        + "<div><h2>Интернет нест</h2><p style='color:#8b98a5'>Сервер ҷавоб надод.</p>"
        + "<button onclick='location.href=\"" + BuildConfig.APP_URL + "\"' "
        + "style='background:#38bdf8;border:0;border-radius:8px;padding:10px 20px;font-size:16px'>"
        + "Дубора</button></div></body></html>";

    private WebView webView;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        getWindow().setStatusBarColor(Color.parseColor("#0b0f14"));

        webView = new WebView(this);
        webView.setBackgroundColor(Color.parseColor("#0b0f14"));
        setContentView(webView);

        WebSettings s = webView.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setCacheMode(WebSettings.LOAD_DEFAULT);

        final String host = Uri.parse(BuildConfig.APP_URL).getHost();
        webView.setWebViewClient(new WebViewClient() {
            @Override
            public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest req) {
                Uri u = req.getUrl();
                if (host != null && host.equals(u.getHost())) return false;
                // Пайвандҳои беруна (Telegram ва ғ.) — дар апи худашон
                startActivity(new Intent(Intent.ACTION_VIEW, u));
                return true;
            }

            @Override
            public void onReceivedError(WebView view, WebResourceRequest req, WebResourceError err) {
                if (req.isForMainFrame()) {
                    view.loadDataWithBaseURL(null, OFFLINE_HTML, "text/html", "utf-8", null);
                }
            }
        });

        if (savedInstanceState != null) {
            webView.restoreState(savedInstanceState);
        } else {
            webView.loadUrl(BuildConfig.APP_URL);
        }
    }

    @Override
    protected void onSaveInstanceState(Bundle out) {
        super.onSaveInstanceState(out);
        webView.saveState(out);
    }

    @Override
    public void onBackPressed() {
        if (webView.canGoBack()) webView.goBack();
        else super.onBackPressed();
    }
}
