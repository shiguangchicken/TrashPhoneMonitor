# A1 审查复现

从原项目根目录运行。需要原工程的 .venv、.cache/pio、.cache/platformio、JDK 21、SDK 35、离线 Gradle 缓存、g++、ngspice 42、FFmpeg 和 Python 3。审查目录须放在项目根目录下。交付压缩包无需覆盖。下列命令将刷新构建缓存及审查结果，修改原工程后基线比对预期会失败。

```bash
mkdir -p .cache/audit
(cd android && ./gradlew --offline --no-daemon --rerun-tasks assembleDebug lintCameraDebug lintViewerDebug testCameraDebugUnitTest testViewerDebugUnitTest)
export PLATFORMIO_CORE_DIR="$PWD/.cache/platformio"
export PLATFORMIO_BUILD_DIR="$PWD/.cache/audit/piobuild"
.cache/pio/bin/pio run -d firmware -j 6
for f in output/*.apk android/app/build/outputs/apk/*/debug/*.apk; do
  "$HOME/Android/Sdk/build-tools/35.0.1/apksigner" verify -v --print-certs "$f"
done
bash audit/run.sh
```

本次使用 Ubuntu 的 ngspice 42+ds-3build1 解包到 .cache/audit/spice。其他机器将 ngspice 加入 PATH 或设置 NGSPICE 指向可执行文件。CadQuery 2.6.1。run.sh 依次执行交付物审计、机械、ngspice、静力和时序估算、原有控制测试、附加主循环测试。最后一项在 A1 上应返回 1 并留下 5 行 FAIL，脚本没有屏蔽这些问题。GPIO 模拟的 delay(1) 固定推进 1000 µs，不包含实际 RTOS、蓝牙栈、指令开销和电机负载。

power.csv 中 ih0 为断开前输入电流，vh0 和 vv0 为断开前各节点电压，vhmin 和 vvmin 为各节点最低值，peak 是前级峰值电流，vvend 是 45 ms 时 V 后电压。电容初始 20 V，14 ms 取基线，15 ms 注入断续。电流单位 A，电压单位 V。模型只用来做灵敏度比较。stability.csv 中总重心偏置是整机量。timing.csv 假设毫秒整数时钟、方向指令有效至第 319 ms。

## Android 复测步骤

在独立临时 AVD 上验证，不要在保存有用户录像的手机上做故障注入。此次 Emulator 36.3.10，Android 15 API 35 x86_64，KVM、SwiftShader、1080 × 2400、模拟后摄。ADB 所有操作指定测试模拟器序列号。两个 APK 同机运行，未接真实设备。

1. 安装 output 中两个 debug APK，在相机端启用录像并通过首次相机、通知权限弹窗。显示测试配对密钥，遥控端用 127.0.0.1 和该密钥连接。不把密钥写入日志。
2. 观察状态和 SurfaceFlinger 视频缓冲，息屏并等到满 5 分钟自动生成 MP4 和下一个 .part。唤醒再次连接，遥控暂停和恢复。反复断开并在重连 5 秒后读取状态，共 10 轮。状态恢复不保证每个视频帧均正常。
3. 吊销并停止。重启相机后用旧遥控会话保存的凭据连接，记录结果，并再停止。模拟器上创建比已有片段旧的 clip-数字.part 稀疏文件，逻辑大小 8 GiB，另建无关文件，重新录像以检查配额策略。单独强制停止进程再手动启动，检查 .part 和新片段。
4. 将第一轮三段按时间顺序作为下列程序的输入。FFmpeg 解码使用原时间基，ffprobe 检查原始包的 PTS 和 DTS。录像仅为虚拟相机数据，未放入审查包。

```bash
python3 audit/video.py .cache/audit/clips/*.mp4
```

首次 IOException 和长帧间隔只记录现象。虚拟机缺少真实蓝牙链路，不能据此判断物理故障率。实际应用应补充可区分配对、网络、编解码与存储原因的错误日志，避免记录密钥和视频内容。
