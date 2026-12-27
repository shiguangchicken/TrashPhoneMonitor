# A5 ONE　单口自装云台

一根外接 USB-C 电源线，一块 ESP32，双轴连续旋转。适配 A3 无壳小米 10 与 S20 FE 夹具，单轴依次运动。Android 未修改。

**用于询价、样件核验和断电试配。20 项实测都未完成，暂不整套下单或直接挂真机。** 建议先试购手机支路 BU3、K4、V、W1。5 V 穿过滑环后几乎没有断续余量，另须先验证撤销许可后的制动延时。

|部位|A5 设计|
|---|---|
|固定操作舱|164 × 62 × 28.5 mm，贴 P01 上表面。一个 Type-C 输入口、一个 ARM/OFF 拨杆、一个 PAIR 键。|
|转台|P03 兼作壳底，前缘齐宽 260，罩高 42 mm，较 A4 低 25 mm。降压、升压、驱动、两只继电器、ESP32 都在盖内。|
|手机背面|右轴穿线，V1/V2 送 5 V，V3/V4 供识别，弯头短线跟随夹具旋转，无电源盒。|

已取消红色急停。正常停止先发 S，抱闸后拨 OFF。OFF 仅撤销运动许可。拔线有延迟，不能当作急停。带电测试须有独立切电、物理防护、桌夹、承托及人员监护。

![A5 实际三维模型](results/assembly.png)

## 怎么认零件

打开 [带中文标注的三维模型](release/review.html)，点零件或引线标签看名称、用途和采购位号。右上角「部件目录」可按位号、中文名或型号查找全部 90 个实体，点选后能透过外壳定位。点「单独查看」可放大，按上一件或下一件逐个浏览。单击空白取消选择。手机端可向下滚动查看详情。

同一开关的按钮和本体、同一电机和电机轴分别显示。目录数量不代表采购数量。模型未单独绘出的线束、紧固件和小电子件以采购总表和接线图为准。

## 先看模型，再询价

- [交互装配图 · 转动和分步查看](release/review.html)　[六步图文安装](docs/在家组装.md)
- [淘宝搜索与离线报价计算](release/buy.html)　[116 行采购总表](docs/采购总表.csv)　[询价话术与 A4 复用说明](docs/采购说明.md)
- [加工说明](docs/加工说明.md)　[平板图纸](release/图纸.html)　[孔位表](docs/孔位.csv)　[面板与防护](release/面板与防护.svg)　[W02 载板图](release/W02.svg)　[载板孔位](docs/载板孔位.csv)
- [小米 10 装配 STEP](release/CAD/A5_Mi10.step)　[S20 FE 装配 STEP](release/CAD/A5_S20FE.step)
- [仿真结果与风险](docs/验证报告.md)　[20 项首件记录](docs/首件检验.csv)

## 交给电气装配人员

- [接线教程与滑环表](docs/电气与线束.md)　[烧录和联调](docs/烧录和联调.md)　[唯一固件镜像](release/images/head-factory-0x0.bin)
- [供电及许可总图](electrical/E00.svg)　[接线图 E01](electrical/E01.svg)　[E02](electrical/E02.svg)　[E03](electrical/E03.svg)
- [引脚表](electrical/pins.csv)　[网络表](electrical/nets.csv)　[输入保护小板](electrical/EF/制作与验收.md)

H 与 V 的定义和旧版不同。EF 为独立 36×24 mm 保护子板。K4 控制手机供电，K5 控制抱闸。不能混用旧版固件、旧插头或旧图纸。

## 查找和复算

解压后用浏览器打开 index.html。release/CAD 是装配及单件 STEP，DXF 是切割轮廓，PRINT 是毫米制 STL。P01、P03、T05、T06、T07 有改动，删除 T08。加工店只收单件图。electrical/EF 有专门的板厂文件。请先看各自说明，主控用洞洞板组合，不存在整机一体主板 Gerber。

复算在解压后的 A5 副本内运行，会重写结果。需 Python 3、NumPy、CadQuery 2.6.1、ezdxf、Shapely 2、Markdown、Gmsh 4.13.1、CalculiX 2.21、ngspice、g++、PlatformIO。将 ccx、ngspice 放在 PATH。图为本次浏览器静态快照，模型变更后需重新截图。qa/package.py 在上一级目录写出压缩包。

```bash
python mechanical/model.py
python mechanical/viewer.py
python mechanical/sheets.py
python mechanical/boards.py
python electrical/net.py
python electrical/topology.py
python electrical/ef.py
python qa/gerber.py
python qa/power.py
python qa/motion.py
python qa/frame.py
python qa/plates.py 7 5 4
python qa/tray.py 5 4 3
python qa/deck.py 9 7 5
python qa/thermal.py
python qa/buy.py
bash qa/firmware-test.sh
pio run -d firmware
PLATFORMIO_CORE_DIR="$HOME/.platformio" PIO_PYTHON="$(command -v python)" bash qa/flash-images.sh
python qa/check.py
python qa/package.py
```
