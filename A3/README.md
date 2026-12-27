# A3-DIY　双轴手机云台

首件试配版 · 两轴连续旋转 · 单轴依次运动 · 适配无壳小米 10 / S20 FE 的标称外形

**现在可以询价、买关键样件和做无电试配。先不要整套下单、装真机或安排批量生产。** 关键尺寸、轴向承载、抱闸总响应、打印件强度和低压电源仍需实测。请先看 [采购说明](docs/采购说明.md)。机械部分适合有手工装配能力的人尝试，电气部分需要焊接、仪表和台架联调。

![A3 实际 CAD 装配预览](results/assembly.png)

## 第一次打开

1. [转动三维模型和分步查看](release/review.html)　[六步图文组装](docs/在家组装.md)
2. [淘宝搜索和报价计算](release/buy.html)　[109 行采购总表](docs/采购总表.csv)　[询价话术和替代限制](docs/采购说明.md)
3. [五张平板孔位图](release/图纸.html)　[加工说明](docs/加工说明.md)　[孔位坐标](docs/孔位.csv)
4. [电源与线束](docs/电气与线束.md)　[烧录与联调](docs/烧录和联调.md)　[点对点网络](electrical/nets.csv)　[引脚表](electrical/pins.csv)
5. [电路 E01](electrical/E01.svg)　[E02](electrical/E02.svg)　[E03](electrical/E03.svg)　[E04](electrical/E04.svg)
6. [仿真结果和限制](docs/验证报告.md)　[18 项实测记录单](docs/首件检验.csv)

## 跟上一版相比

- 用 4 根 2020 型材、4 个 KFL001、4 个 SHF12 和定尺圆轴搭起主体。用平板切割开孔替代专用金属立臂和轴承孔加工，不要求家里车床、铣床或焊接金属。
- 两轴都用 2GT 20/60 齿轮和闭口带，俯仰保留失电抱闸。H 固定大轮，V 驱动大轮。手机用一套加筋 PETG 框，配不同厚度软垫。T03/T04 定位两只滑环，外罩选通风透明罩。体积较大，需夹在稳固桌面。
- 保留 A2-CN 电气保护架构和蓝牙名称 TPM-A2，驱动细分和固件已更改。请勿混用旧图与镜像。未修改 Android。额外电气模块、两只滑环和带闸电机仍是预算风险。价格以卖家回传为准。
- 发给加工店的是 5 张 DXF、4 个 STL 和九件 STEP 以及说明，均各一件。两套 A3_ 开头的 STEP 是同一装配分别放两种手机，勿下加工单。加工包不含整机电路、固件或用户数据。

## 文件位置与复算

解压后保持目录结构，用本地浏览器打开 index.html，页面没有外部脚本。release/CAD 为 STEP，release/PRINT 为 STL，release/DXF 为净轮廓，release/images 为两份合并固件，results 为逐项数据。图中标准件为安装包络，电路为模块级装配，不包含 PCB、实际走线、定制外壳或量产认证。

源码位于 mechanical、firmware、electrical、qa。复算需要 Python 3、CadQuery 2.6.1、ezdxf、NumPy、Gmsh 4.13.1、CalculiX 2.21、ngspice、g++、PlatformIO 和 Python Markdown。下列命令在解压的 A3 目录执行，先安装相应依赖并将 ccx 和 ngspice 加到 PATH。flash-images.sh 要指定安装有 esptool 依赖的 Python，并将 PLATFORMIO_CORE_DIR 指向本机工具目录。运行会重写输出，请在副本上执行。tray_before.csv 为改版前存档。配图是本版静态快照，改 CAD 后需另渲染。

```bash
python mechanical/model.py
python mechanical/viewer.py
python mechanical/sheets.py
python electrical/net.py
python qa/parts.py
python qa/buy.py
python qa/motion.py
python qa/frame.py
python qa/plates.py 7 5 4
python qa/tray.py 5 4 3
python qa/power.py
python qa/reserve.py
python qa/motor.py
bash qa/firmware-test.sh
pio run -d firmware
PLATFORMIO_CORE_DIR="$HOME/.platformio" PIO_PYTHON="$(command -v python)" bash qa/flash-images.sh
python qa/check.py
```
