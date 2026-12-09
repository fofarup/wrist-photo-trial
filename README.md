# 手腕照片识别 · Windows 试用版

1. 下载并解压源码 ZIP 到你有写入权限的文件夹。
2. 如未安装 Python，请先安装 Windows 64 位 Python 3.12 至 3.14。
   下载地址 https://www.python.org/downloads/windows/
3. 双击 Start-Wrist.bat。首次需要联网安装依赖，启动后会自动打开网页。
   如果浏览器没有自动打开，把启动窗口显示的 http://127.0.0.1: 网址复制到浏览器。
4. 选一张 JPG、PNG 或 WebP 照片。如果能看到掌心和掌侧手腕，勾选确认。
   点击“识别这张照片”，然后预览或下载 PNG。选下一张即可继续。
5. 试用结束后关闭启动窗口。

蓝点为手腕和掌根，橙框为根据外形估算的桡动脉候选区。
橙框还没有用实际桡动脉标注校准。掌侧由操作者确认。
照片在本机处理，无需 API Key。

模型为 Google MediaPipe Hand Landmarker。
模型来源 https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task
MediaPipe https://github.com/google-ai-edge/mediapipe

## 演示视频

[下载演示视频（MP4）](https://raw.githubusercontent.com/fofarup/wrist-photo-trial/main/demo/wrist-photo-demo.mp4)
