# A4 ONE　单口自装云台

一根外接 USB-C 电源线，一块 ESP32，双轴连续旋转。适配 A3 无壳小米 10 与 S20 FE 夹具，单轴依次运动。Android 未修改。

**当前可询价、核对样件和断电试配。禁止直接整批采购或先用真机带载。** 双轴机构、板件和原夹具沿用 A3。原外置控制箱移入固定前舱、转台罩与手机背罩，增加左侧皮带罩。前舱用两个舌片固定于底板下，向前伸出 112 mm，急停按钮再向前约 31 mm。外部透明隔离罩、桌夹和适配器仍须另备。

![A4 实际三维模型](results/assembly.png)

## 怎么认零件

打开 [带中文标注的三维模型](release/review.html)，点零件或引线标签看名称、用途和采购位号。右上角「部件目录」可按位号、中文名或型号查找全部 82 个实体，点选后能透过外壳定位。点「单独查看」可放大，按上一件或下一件逐个浏览。单击空白取消选择。手机端可向下滚动查看详情。

同一开关的按钮和本体、同一电机和电机轴分别显示。目录数量不代表采购数量。模型未单独绘出的线束、紧固件和小电子件以采购总表和接线图为准。

## 已有 A3 时

[升级补购计算器](release/upgrade.html)　[118 项新旧对照](docs/A3升级核对表.csv)　[最少补购 27 行](docs/A3升级补购.csv)

假定已有 A3 整套未耗用材料。实际能抵扣多少，以手中型号、尺寸、余料和检验结果为准。T05～09 是新增外壳。已有 A3 时勿重新订原板件和夹具。即使零件复用，线束、电源、保护和固件仍要按 A4 重新装配。

## 先看模型，再询价

- [交互装配图 · 转动和分步查看](release/review.html)　[六步图文安装](docs/在家组装.md)
- [淘宝搜索与离线报价计算](release/buy.html)　[118 行采购总表](docs/采购总表.csv)　[询价话术与 A3 复用说明](docs/采购说明.md)
- [加工说明](docs/加工说明.md)　[平板图纸](release/图纸.html)　[孔位表](docs/孔位.csv)
- [小米 10 装配 STEP](release/CAD/A4_Mi10.step)　[S20 FE 装配 STEP](release/CAD/A4_S20FE.step)
- [仿真结果与风险](docs/验证报告.md)　[20 项首件记录](docs/首件检验.csv)

## 交给电气装配人员

- [接线教程与滑环表](docs/电气与线束.md)　[烧录和联调](docs/烧录和联调.md)　[唯一固件镜像](release/images/head-factory-0x0.bin)
- [供电及急停总图](electrical/E00.svg)　[接线图 E01](electrical/E01.svg)　[E02](electrical/E02.svg)　[E03](electrical/E03.svg)
- [引脚表](electrical/pins.csv)　[网络表](electrical/nets.csv)　[输入保护小板](electrical/EF/制作与验收.md)

A4 在转台处理运动和蓝牙，按键经 H 滑环回传。以 20 V 穿滑环，在手机附近降至 5 V，另用 XL6009 给 24 V 抱闸升压。机内分区供电可减少充电压降。需要单独制作一块 36×24 mm EF 保护小板，其余为模块、离散器件和线束。外观采用雾白、暖铜和深灰，颜色可在模型里切换，正式装机保留红色急停。尺寸和价格都应向卖家核对。模块实际布线、散热和过流保护仍待样机验证。

## 查找和复算

解压后用浏览器打开 index.html。release/CAD 是装配及单件 STEP，DXF 是切割轮廓，PRINT 是毫米制 STL。P01～05、T01～04 是 A3 兼容件。T05～09 为新增外壳。加工店只收单件图。electrical/EF 有专门的板厂文件。请先看各自说明，主控用洞洞板组合，不存在整机一体主板 Gerber。

复算在解压后的 A4 副本内运行，会重写结果。需 Python 3、NumPy、CadQuery 2.6.1、ezdxf、Shapely 2、Markdown、Gmsh 4.13.1、CalculiX 2.21、ngspice、g++、PlatformIO。将 ccx、ngspice 放在 PATH。图为本次浏览器静态快照，模型变更后需重新截图。results/first 是早期对照数据。qa/package.py 在上一级目录写出压缩包。

```bash
python mechanical/model.py
python mechanical/viewer.py
python mechanical/sheets.py
python electrical/net.py
python electrical/topology.py
python electrical/ef.py
python qa/gerber.py
python qa/power.py
python qa/motion.py
python qa/frame.py
python qa/plates.py 7 5 4
python qa/tray.py 5 4 3
python qa/upgrade.py
python qa/buy.py
bash qa/firmware-test.sh
pio run -d firmware
PLATFORMIO_CORE_DIR="$HOME/.platformio" PIO_PYTHON="$(command -v python)" bash qa/flash-images.sh
python qa/check.py
python qa/package.py
```
