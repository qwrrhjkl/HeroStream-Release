# HeroStream 离线环境核对

参考环境为 Ubuntu 24.04.4 x86_64、内核 7.0.0-44-generic、Node.js 22.23.1 和 FFmpeg 7.1.2。参考硬件为 RTX 5060 和 DeckLink Duo 2，驱动分别为 595.91.07 和 Desktop Video 16.1a3。

在本目录执行 bash check.sh /opt/StreamHub/runtime/ffmpeg/bin 可离线核对主要软件包和两个媒体文件。返回 0 表示所列项目匹配，非零时请核对差异和工具路径。

当前仅提供参考清单。首装前仍需解析完整依赖，准备本地软件源、内核头、浏览器和字体，按许可导入显卡及采集卡驱动。空机验收需覆盖断网安装、自启、改密、激活、采集、双目标推流、录制、升级与回退。
