package cn.tpm;

import android.app.AlertDialog;
import android.graphics.Bitmap;
import android.graphics.Color;
import android.view.WindowManager;
import android.widget.ImageView;
import android.widget.Toast;
import com.google.zxing.common.BitMatrix;
import java.util.LinkedHashMap;

final class PairingDialog {
    private final Main owner;
    private AlertDialog dialog;

    PairingDialog(Main owner) { this.owner = owner; }

    void dismiss() {
        if (dialog != null) dialog.dismiss();
        dialog = null;
    }

    void show(LinkedHashMap<String, String> addresses) {
        if (addresses.isEmpty()) {
            Toast.makeText(owner, "请先连接 Wi-Fi 或 VPN，再显示配对二维码", Toast.LENGTH_LONG).show();
            return;
        }
        String[] hosts = addresses.keySet().toArray(new String[0]);
        if (hosts.length == 1) {
            display(hosts[0]);
            return;
        }
        String[] labels = new String[hosts.length];
        for (int i = 0; i < hosts.length; i++) labels[i] = addresses.get(hosts[i]) + "  " + hosts[i];
        dialog = new AlertDialog.Builder(owner).setTitle("选择遥控端可访问的地址")
            .setItems(labels, (d, i) -> display(hosts[i])).setNegativeButton("取消", null).show();
    }

    private void display(String host) {
        try {
            BitMatrix qr = Pairing.qr(host, Identity.code(owner), 768);
            int side = qr.getWidth();
            int[] pixels = new int[side * side];
            for (int y = 0; y < side; y++)
                for (int x = 0; x < side; x++)
                    pixels[y * side + x] = qr.get(x, y) ? Color.BLACK : Color.WHITE;
            ImageView image = new ImageView(owner);
            image.setImageBitmap(Bitmap.createBitmap(pixels, side, side, Bitmap.Config.ARGB_8888));
            image.setContentDescription("配对二维码");
            image.setAdjustViewBounds(true);
            image.setMaxHeight(Math.min(owner.dp(300), owner.getResources().getDisplayMetrics().heightPixels / 2));
            dialog = new AlertDialog.Builder(owner).setTitle("扫码配对  ·  " + host)
                .setMessage("请用云台遥控扫码。二维码含访问密钥，只向可信设备展示。")
                .setView(image).setPositiveButton("关闭", null).create();
            dialog.getWindow().addFlags(WindowManager.LayoutParams.FLAG_SECURE);
            dialog.setOnDismissListener(d -> { if (dialog == d) dialog = null; });
            dialog.show();
        } catch (Exception e) {
            Toast.makeText(owner, "生成二维码失败，请重试或使用手动配对", Toast.LENGTH_LONG).show();
        }
    }
}
