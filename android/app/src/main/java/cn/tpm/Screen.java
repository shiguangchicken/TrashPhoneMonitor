package cn.tpm;
import android.app.*;
import android.graphics.*;
import android.os.*;
import android.view.*;
import android.widget.*;

abstract class Screen extends Activity {
    LinearLayout root;
    final Handler ui = new Handler(Looper.getMainLooper());
    int dp(int n){return Math.round(n*getResources().getDisplayMetrics().density);}
    @Override public void onCreate(Bundle b){
        super.onCreate(b);
        ScrollView scroll=new ScrollView(this);
        scroll.setBackgroundColor(0xffedf3f4);
        root=new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        scroll.addView(root);
        root.setOnApplyWindowInsetsListener((v,i)->{
            v.setPadding(dp(20),dp(20)+i.getSystemWindowInsetTop(),dp(20),dp(22)+i.getSystemWindowInsetBottom());
            return i;
        });
        setContentView(scroll);
    }
    TextView label(String s,int size){
        TextView t=new TextView(this);
        t.setText(s);t.setTextColor(0xff193946);t.setTextSize(size);
        t.setPadding(0,dp(8),0,dp(8));root.addView(t);return t;
    }
    Button button(String s,View.OnClickListener fn){
        Button t=new Button(this);t.setText(s);t.setTextSize(16);
        t.setBackgroundTintList(android.content.res.ColorStateList.valueOf(0xff076d69));
        t.setTextColor(Color.WHITE);t.setOnClickListener(fn);root.addView(t);return t;
    }
}
