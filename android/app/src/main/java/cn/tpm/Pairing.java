package cn.tpm;

import com.google.zxing.BarcodeFormat;
import com.google.zxing.EncodeHintType;
import com.google.zxing.WriterException;
import com.google.zxing.common.BitMatrix;
import com.google.zxing.qrcode.QRCodeWriter;
import com.google.zxing.qrcode.decoder.ErrorCorrectionLevel;
import java.util.Collections;

final class Pairing {
    private static final String PREFIX = "TPM1|" + Wire.PORT + "|";
    final String host, key;

    private Pairing(String host, String key) {
        this.host = host;
        this.key = key;
    }

    static boolean validKey(String key) {
        return key.matches("[A-Za-z0-9_-]{22}[.][A-Za-z0-9_-]{22}");
    }

    // Accept only literal private IPv4 or VPN addresses. Do not resolve scanned text via DNS.
    static boolean validHost(String host) {
        String[] octets = host.split("\\.", -1);
        if (octets.length != 4) return false;
        for (String part : octets) {
            if (!part.matches("0|[1-9][0-9]{0,2}") || Integer.parseInt(part) > 255) return false;
        }
        int a = Integer.parseInt(octets[0]), b = Integer.parseInt(octets[1]);
        return a == 10 || (a == 172 && b >= 16 && b <= 31) ||
               (a == 192 && b == 168) || (a == 100 && b >= 64 && b <= 127);
    }

    static Pairing parse(String text) {
        if (text == null || text.length() > 80 || !text.startsWith(PREFIX)) return null;
        int split = text.indexOf('|', PREFIX.length());
        if (split < 0) return null;
        String host = text.substring(PREFIX.length(), split);
        String key = text.substring(split + 1);
        return validHost(host) && validKey(key) ? new Pairing(host, key) : null;
    }

    static BitMatrix qr(String host, String key, int side) throws WriterException {
        if (!validHost(host) || !validKey(key)) throw new IllegalArgumentException();
        return new QRCodeWriter().encode(PREFIX + host + "|" + key, BarcodeFormat.QR_CODE,
                side, side, Collections.singletonMap(EncodeHintType.ERROR_CORRECTION, ErrorCorrectionLevel.M));
    }
}
