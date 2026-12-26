package cn.tpm;

import android.app.AlertDialog;
import android.view.WindowManager;
import com.google.zxing.BarcodeFormat;
import com.journeyapps.barcodescanner.CameraPreview;
import com.journeyapps.barcodescanner.DecoratedBarcodeView;
import com.journeyapps.barcodescanner.DefaultDecoderFactory;
import java.util.Collections;

final class PairingScanner {
    private final AlertDialog dialog;
    private final DecoratedBarcodeView scanner;

    PairingScanner(Main owner) {
        scanner = new DecoratedBarcodeView(owner);
        scanner.setDecoderFactory(new DefaultDecoderFactory(Collections.singleton(BarcodeFormat.QR_CODE)));
        scanner.setStatusText("将相机端的配对二维码放入框内");
        dialog = new AlertDialog.Builder(owner).setTitle("扫码配对").setView(scanner)
                .setNegativeButton("取消", null).create();
        dialog.getWindow().addFlags(WindowManager.LayoutParams.FLAG_SECURE);
        dialog.setOnDismissListener(d -> scanner.pause());
        scanner.getBarcodeView().addStateListener(new CameraPreview.StateListener() {
            public void previewSized() {}
            public void previewStarted() {}
            public void previewStopped() {}
            public void cameraClosed() {}
            public void cameraError(Exception error) {
                if (!dialog.isShowing()) return;
                dismiss();
                owner.state.setText("无法打开摄像头，请检查权限或手动配对");
            }
        });
        scanner.decodeContinuous(result -> {
            if (!dialog.isShowing()) return;
            Pairing pair = Pairing.parse(result.getText());
            if (pair == null) {
                scanner.setStatusText("二维码无效，请扫描相同版本的云台相机配对码");
                return;
            }
            dismiss();
            owner.host.setText(pair.host);
            owner.code.setText(pair.key);
            owner.state.setText("已识别相机，请核对地址后点连接");
        });
        dialog.show();
        scanner.resume();
    }

    void dismiss() {
        scanner.getBarcodeView().stopDecoding();
        dialog.dismiss();
    }
}
