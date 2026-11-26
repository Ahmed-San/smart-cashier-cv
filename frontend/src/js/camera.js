import { FRAME_INTERVAL_MS, FRAME_WIDTH, JPEG_QUALITY } from "./config.js";

export class LiveCamera {
  constructor(videoElement, onFrame, onError) {
    this.video = videoElement;
    this.onFrame = onFrame;
    this.onError = onError;
    this.stream = null;
    this.timerId = null;
    this.inFlight = false;
    this.canvas = document.createElement("canvas");
    this.context = this.canvas.getContext("2d", { alpha: false });
  }

  async start() {
    if (!navigator.mediaDevices?.getUserMedia) {
      throw new Error("المتصفح لا يدعم تشغيل الكاميرا، أو أن الصفحة ليست ضمن سياق آمن HTTPS/localhost.");
    }
    this.stream = await navigator.mediaDevices.getUserMedia({
      audio: false,
      video: { facingMode: { ideal: "environment" }, width: { ideal: 1280 }, height: { ideal: 720 } },
    });
    this.video.srcObject = this.stream;
    await this.video.play();
  }

  startSampling() {
    this.stopSampling();
    this.timerId = window.setInterval(() => this.captureEphemeralFrame(), FRAME_INTERVAL_MS);
  }

  async captureEphemeralFrame() {
    if (this.inFlight || !this.video.videoWidth || !this.context) return;
    this.inFlight = true;
    try {
      const scale = Math.min(1, FRAME_WIDTH / this.video.videoWidth);
      this.canvas.width = Math.round(this.video.videoWidth * scale);
      this.canvas.height = Math.round(this.video.videoHeight * scale);
      this.context.drawImage(this.video, 0, 0, this.canvas.width, this.canvas.height);
      const blob = await new Promise((resolve) => this.canvas.toBlob(resolve, "image/jpeg", JPEG_QUALITY));
      if (blob) await this.onFrame(blob);
    } catch (error) {
      this.onError(error);
    } finally {
      this.inFlight = false;
    }
  }

  stopSampling() {
    if (this.timerId !== null) window.clearInterval(this.timerId);
    this.timerId = null;
  }

  stop() {
    this.stopSampling();
    if (this.stream) this.stream.getTracks().forEach((track) => track.stop());
    this.stream = null;
    this.video.srcObject = null;
  }
}
