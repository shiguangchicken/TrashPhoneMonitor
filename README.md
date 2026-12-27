# 旧手机双轴监控云台 · TrashPhoneMonitor

## 从云端继续开发

以 GitHub `shiguangchicken/TrashPhoneMonitor` 的 `main` 分支为起点。手机端使用 [A2 Android 工程](A2/android/README.md)，最新自制云台设计见 [A5 ONE](A5/README.md)。根目录的 `android/`、`firmware/` 和下方原始说明对应 A1。各版配对方式、固件和接线有差异，按版本查阅。

- **手机端**　小米 10 或三星 S20 FE 作为相机，另一台 Android 手机预览和遥控。两端调试 APK 在 [A2/release/images](A2/release/images/)。构建需要 JDK 21、Android SDK 35 和 Gradle 依赖，详见 A2 手机端说明。签名密钥、SDK 本机路径、缓存与虚拟环境不随仓库迁移。
- **硬件**　A5 的单口 USB-C 供电、双轴连续旋转与 ESP32 控制仍在样机验证阶段。[20 项首件实测](A5/docs/首件检验.csv)尚未完成。先看[验证报告](A5/docs/验证报告.md)和[蓝牙控制协议](A5/docs/烧录和联调.md)。云端软件测试不能代替带载、断电和制动实测。
- **历史资料**　[A1 审核](audit/README.md)、[A2](A2/README.md)、[A2 国内版](A2-CN/README.md)、[分项询价包](CN1-RFQ/)、[A3](A3/README.md)、[A4](A4/README.md) 及根目录各版 ZIP 均供追溯。A5 的重建依赖和命令在对应 README 末尾，重新打包会覆盖生成文件。

在仓库根目录运行下列命令可离线校验各版清单并运行 A5 固件逻辑测试，需要 Bash、GNU coreutils 和 g++。

```bash
for dir in A2 A2-CN A3 A4 A5; do
  (cd "$dir" && sha256sum --quiet -c SHA256SUMS) || exit 1
done
bash A5/qa/firmware-test.sh
```

### 下一步候选方案（A6，尚未定型）

评估直接改装成品两轴云台，减少加工和装配。可比较 [YT-1200](https://m.media-amazon.com/images/I/91YdhaUtGEL.pdf) 的遥控器按键改装、[微雪 24984](https://www.waveshare.com/wiki/2-Axis_Pan-Tilt_Camera_Module) 的 ESP32 串口控制和 [IQR-PTU2](https://www.iqr-robot.com/zh/products/self-developed/ptu2) 的 RS485 控制。优先核实竖装手机与夹具的负载和重心、插线转角、长期供电、掉线停车以及 A2 蓝牙协议兼容性。是否放宽双轴无限旋转和单口供电要求仍待决定。

## A1 原始说明

三星 Galaxy S20 FE 和小米 10 共用一套竖装支架，室内桌放。目标为水平、俯仰均能连续整圈旋转、固定 USB-C PD 供电。手机间用加密视频连接，相机手机向 ESP32 转发运动指令。

**当前交付是可编译、可试用的工程原型。机械图用于评审和询价，尚不能直接投产。** 请先试用两端 App，再锁定电机、滑环、充电线、轴承、夹具和电子模块。

## 文件导航

| 文件 | 用途 |
|---|---|
| [离线装配预览](output/review.html) | 浏览器打开。拖动、缩放、连续旋转、切换配色，点「供电路径」查看双滑环 |
| [二维外形图](output/A1_layout.png) · [DXF](output/A1_layout.dxf) | 小米 10 正视、侧视、俯视及供电路径，单位 mm |
| [S20 FE](output/A1_S20FE.step) · [小米 10](output/A1_Mi10.step) · [最大包络](output/A1_max.step) | 三套 STEP 装配，搭配[间隙计算](output/clearance.csv) |
| [硬件方案与放行清单](docs/hardware.md) · [初选物料表](docs/BOM-A1.csv) | 原理、选型、接口、试验和待补图纸 |
| [相机 APK](output/TPM-camera-debug.apk) · [遥控 APK](output/TPM-viewer-debug.apk) | Android 10 及以上，调试签名，仅供验证 |
| [Android 工程](android/) · [固件](firmware/) · [机械脚本](mechanical/) | 源文件和构建入口 |
| [验证记录](docs/validation.md) | 已完成和仍需完成的测试 |

[外观截图](output/A1_review.png) · [供电路径截图](output/A1_power.png) · [内部结构截图](output/A1_internal.png) · [环轨覆盖检查](output/contacts.csv)

A1 采用两个独立的直流旋转接口。后方外接线固定于底座，右臂的线固定于转台，手机短线固定于夹具。三个区域的导线互不跨越转动间隙。两个轴都可以分别连续同向转动，当前遥控协议每次控制一个方向。页面上的连续旋转为几何演示。固件改用双路步进驱动，不能按上版舵机方案接线。

## 两台安卓手机即可试用

1. 任选一台竖放，充电口向下，安装相机 APK，另一台安装遥控 APK。先接入同一可互访的 Wi-Fi。没有实体云台时保持「仅视频模式」。请仅在有权拍摄的场所使用。
2. 在相机手机前台点「启动监控和循环录像」，允许使用相机和通知。显示「录像中」后点「显示配对二维码」。若出现多个地址，同一 Wi-Fi 下通常选 wlan0。二维码内含完整访问密钥，仅向可信遥控端展示，切出页面自动隐藏。
3. 遥控端点「扫码配对」，授予相机权限后对准二维码。地址和密钥会自动填好，核对地址后点「连接 / 断开」。请使用同一代的两端应用，A1 和 A2 的二维码不能混用。若画面颠倒，可手动旋转 180°。当前仅支持一个在线遥控端。
4. 锁定相机手机屏幕，观察遥控端画面和状态。遥控端可暂停和恢复本地录像。遥控端退出会断开预览，相机端继续按原设置工作。按住方向键发送运动指令，松开停止，需另接 ESP32 和云台。
5. 在相机端「查看已完成的录像」可查看已封装片段。在相机端点「停止监控」结束采集。更换遥控者时使用「吊销密钥并停止」，再启动后配对。请勿直接划掉进程或断电，否则当前 MP4 可能损坏。

### 手动配对与重连

切换网络或路由器重新分配地址后，请关闭相机端二维码窗口再重新打开，选择当前可用的地址并重新扫码。若密钥仍在遥控端，也可只修改地址。

没有摄像头或不授予扫码权限时，在相机端点「手动配对 · 显示 / 隐藏密钥」，长按复制，通过可信方式传给遥控端。遥控端输入相机地址（不含协议与端口），粘贴完整密钥并连接。遥控端只记住地址，进程退出后需重新扫码或粘贴密钥。二维码不会自动过期，若有泄露请立即点「吊销密钥并停止」，再启动并重新配对。

### 外网访问

A1 选择额外安装 [Tailscale Android](https://tailscale.com/docs/install/android) 的方式。两端加入同一受控私网，允许遥控手机访问相机手机 TCP 39451。遥控端关 Wi-Fi 切到蜂窝数据后，填相机的 Tailscale IPv4 地址及同一密钥，重新连接。实际能否直连或经中继取决于网络，[连接方式说明](https://tailscale.com/docs/reference/connection-types)。需要实际验证所在地网络和两台手机的后台 VPN 行为。未代为注册、安装到手机或配置账号。

本版接受回环、私网和 100.64.0.0/10 等地址，传输采用 TLS，配对密钥包含服务器公钥指纹和随机访问令牌。不要将监听端口映射到公网。调试版本允许调试访问，密钥保存在应用私有偏好设置，未完成正式安全审查。外网完全由两端应用自行联网的后续方案可采用 WebRTC、鉴权信令及 [TURN 中继](https://webrtc.org/getting-started/turn-server)，本版未部署这些服务。

### 运行边界

- Camera2 → MediaCodec H.264 → MediaMuxer 写 MP4，同时可向已认证的遥控端发送同一编码流。目标 1280 × 720、30 fps、1.5 Mbit/s，无音频，实际帧率和码率随设备变化。按目标码率连续观看约 675 MB/小时，不含网络开销。
- 约每 5 分钟在关键帧处分段，保留约 8 GiB，按目标码率约 12.7 小时。[三星 SM-G7810 实测](docs/validation.md)一段 5 分钟录像约 93.45 MB，平均码率 2.49 Mbit/s。照此估算，每小时占约 1.12 GB，8 GiB 可保留约 7.6 小时。实际时长随画面和可用空间变化。
- 新段开始时检查约 1 GiB 可用空间，按需清除本应用最早片段。录像位于相机端应用专属 Movies/TPM 目录。卸载或清除数据前请自行导出需要的片段。当前没有远程历史回放、自动云备份、音频、云台绝对角度或断线自动重连。
- 使用相机前台服务并显示通知。必须在相机端界面启动。三星 SM-G7810（Android 13）短测中息屏后预览和自动分段均正常。强制停止、重启或系统回收后需现场重新启动。此限制见 [Android 相机前台服务说明](https://developer.android.com/develop/background-work/services/fgs/service-types#camera) 和 [后台启动限制](https://developer.android.com/develop/background-work/services/fgs/restrictions-bg-start)。小米 10、长时间省电策略和充电温升尚未验证。
- 调试启动自动开始录制。遥控端可暂停录像，不能从已停止的相机端远程唤起摄像头。遥控方向超时只保护控制路径，不能替代独立硬件急停。

## 本机开发

用已安装的 Android Studio 打开 android 目录，选择 cameraDebug 或 viewerDebug。使用 JDK 21、SDK 35、Gradle 9.1.0、AGP 8.9.1。原机路径为 /home/meng/Software/android-studio-2025.2.3.9/android-studio。下列命令从项目根目录执行。其他电脑需设置 ANDROID_HOME，首次 Gradle 构建需联网并去掉 --offline。

```bash
(cd android && ./gradlew --offline assembleDebug testCameraDebugUnitTest testViewerDebugUnitTest)
export PLATFORMIO_CORE_DIR="$PWD/.cache/platformio"
.cache/pio/bin/pio run -d firmware -j 4
g++ -std=c++11 -Wall -Wextra -Werror firmware/test/check.cpp -o /tmp/tpm-motion-check && /tmp/tpm-motion-check
export XDG_CACHE_HOME="$PWD/.cache" MPLCONFIGDIR="$PWD/.cache/mpl"
.venv/bin/python mechanical/layout.py
.venv/bin/python mechanical/contact_check.py
.venv/bin/python mechanical/drawing.py
.venv/bin/python mechanical/viewer.py
```

本机已在 .venv 下安装 CadQuery，在 .cache/pio 下安装 PlatformIO。迁移时用 Python 3.12 分别创建虚拟环境，安装 mechanical/requirements.txt 及 platformio==6.2.0。ESP32 应用分区镜像 TPM-esp32-app.bin 不是整片 Flash 镜像。使用 firmware 工程选择对应板卡与串口后通过 PlatformIO 上传，切勿把单独的应用镜像写到地址 0。实物调试前请先阅读硬件说明。
