# HeroStream 离线依赖安装

仅供隔离的 Ubuntu 24.04 x86_64 空机测试。参考内核 7.0.0-44-generic，显卡 RTX 5060，采集卡 DeckLink Duo 2。使用 Python 3.12 和受信任的只读介质，在本目录执行。

1. python3 install_deps.py /mnt/usb/debs verify 校验 74 个文件，忽略清单之外的旧驱动。
2. python3 install_deps.py /mnt/usb/debs 检查平台、设备及已有安装，再模拟本地 APT 安装。缺依赖时查看日志并补齐构建清单。
3. 仅在隔离测试机执行 sudo python3 install_deps.py /mnt/usb/debs install。预检通过后安装依赖，软件包脚本可能启动系统服务。日志位置在首行。安装失败不会自动回滚系统，请先准备快照。

当前内核的 NVIDIA 模块包由已安装文件和 dpkg 元数据重建，尚需验证模块加载和 Secure Boot。仓库只提供工具和哈希。软件包、应用运行时、授权和服务初始化另行准备。
