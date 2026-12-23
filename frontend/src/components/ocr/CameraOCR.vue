<template>
  <div class="camera-ocr">
    <video v-show="cameraReady" ref="video" autoplay playsinline width="320" height="240"></video>
    <canvas ref="canvas" style="display:none;"></canvas>
    <p v-if="!cameraReady" class="camera-hint">{{ cameraHint }}</p>
    <div class="control-buttons">
      <button @click="takePhoto" class="btn" :disabled="!cameraReady || isBusy">拍照</button>
      <button @click="openFilePicker" class="btn btn-secondary" :disabled="isBusy">上传图片</button>
      <button v-if="photoData" @click="uploadPhoto" class="btn" :disabled="isBusy">
        {{ isBusy ? '识别中...' : '识别页面' }}
      </button>
    </div>
    <input
      ref="fileInput"
      type="file"
      accept="image/*"
      class="hidden-input"
      @change="handleFileChange"
    />
    <img v-if="photoData" :src="photoData" alt="页面预览" class="preview-image" width="160" />
    <p v-if="statusText" class="status-text">{{ statusText }}</p>
    <p v-if="errorText" class="error-text">{{ errorText }}</p>
  </div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount } from 'vue'
import ocrService from '../../services/ocrService'

const video = ref(null)
const canvas = ref(null)
const fileInput = ref(null)
const photoData = ref('')
const photoBlob = ref(null)
const cameraReady = ref(false)
const cameraHint = ref('正在打开摄像头...')
const isBusy = ref(false)
const statusText = ref('')
const errorText = ref('')
const emits = defineEmits(['ocr-result', 'ocr-status'])
let mediaStream = null

onMounted(() => {
  if (!navigator.mediaDevices?.getUserMedia) {
    cameraHint.value = '当前环境没有摄像头，请上传页面图片。'
    emits('ocr-status', { camera: 'error', page: 'idle', ai: 'idle', captured: 'idle' })
    return
  }

  navigator.mediaDevices.getUserMedia({ video: { facingMode: 'environment' } })
    .then(stream => {
      mediaStream = stream
      if (video.value) {
        video.value.srcObject = stream
      }
      cameraReady.value = true
      cameraHint.value = ''
      emits('ocr-status', { camera: 'ready', page: 'idle', ai: 'idle', captured: 'idle' })
    })
    .catch(() => {
      cameraHint.value = '无法访问摄像头，请上传页面图片。'
      emits('ocr-status', { camera: 'error', page: 'idle', ai: 'idle', captured: 'idle' })
    })
})

onBeforeUnmount(() => {
  if (mediaStream) {
    mediaStream.getTracks().forEach(track => track.stop())
  }
})

function takePhoto() {
  if (!video.value || !canvas.value) return
  emits('ocr-status', { camera: 'working', page: 'idle', ai: 'idle', captured: 'idle' })
  const width = video.value.videoWidth || 640
  const height = video.value.videoHeight || 480
  canvas.value.width = width
  canvas.value.height = height
  const ctx = canvas.value.getContext('2d')
  ctx.drawImage(video.value, 0, 0, width, height)
  photoData.value = canvas.value.toDataURL('image/jpeg', 0.92)
  canvas.value.toBlob(blob => {
    photoBlob.value = blob
  }, 'image/jpeg', 0.92)
  errorText.value = ''
  statusText.value = '已拍照，点击“识别页面”。'
  emits('ocr-status', { camera: 'ready', page: 'idle', ai: 'idle', captured: 'idle' })
}

function openFilePicker() {
  fileInput.value?.click()
}

function handleFileChange(event) {
  const file = event.target.files?.[0]
  if (!file) return
  photoBlob.value = file
  photoData.value = URL.createObjectURL(file)
  errorText.value = ''
  statusText.value = '已选择图片，点击“识别页面”。'
  event.target.value = ''
}

async function uploadPhoto() {
  if (!photoBlob.value && photoData.value) {
    photoBlob.value = await (await fetch(photoData.value)).blob()
  }
  if (!photoBlob.value) {
    errorText.value = '请先拍照或上传图片。'
    return
  }

  try {
    isBusy.value = true
    errorText.value = ''
    statusText.value = '正在识别页面文字...'
    emits('ocr-status', { camera: 'working', page: 'detecting', ai: 'idle', captured: 'idle' })
    emits('ocr-status', { camera: 'ready', page: 'done', ai: 'processing', captured: 'idle' })

    const result = await ocrService.recognizeImage(photoBlob.value)
    statusText.value = result.source === 'tesseract' ? '已用本地识别完成。' : '识别完成。'
    emits('ocr-result', result)
    emits('ocr-status', { camera: 'ready', page: 'done', ai: 'done', captured: 'updated' })

    setTimeout(() => {
      emits('ocr-status', { camera: cameraReady.value ? 'ready' : 'error', page: 'idle', ai: 'idle', captured: 'idle' })
    }, 2000)
  } catch (error) {
    console.error('识别失败:', error)
    errorText.value = error?.error || error?.message || '识别失败，请重试。'
    emits('ocr-status', { camera: cameraReady.value ? 'ready' : 'error', page: 'error', ai: 'error', captured: 'error' })
  } finally {
    isBusy.value = false
  }
}
</script>

<style scoped>
.camera-ocr {
  max-width: 340px;
}

.camera-hint,
.status-text,
.error-text {
  font-size: 0.75rem;
  margin: 0.35rem 0 0;
}

.camera-hint,
.status-text {
  color: #4b5563;
}

.error-text {
  color: #dc2626;
}

.control-buttons {
  margin-top: 0.5rem;
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
}

.btn {
  padding: 0.4em 0.8em;
  background: #2563eb;
  color: #fff;
  border-radius: 4px;
  border: none;
  cursor: pointer;
  font-size: 0.8rem;
}

.btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.btn:hover:not(:disabled) {
  background: #1d4ed8;
}

.btn-secondary {
  background: #4b5563;
}

.btn-secondary:hover:not(:disabled) {
  background: #374151;
}

.preview-image {
  margin-top: 0.5rem;
  border: 1px solid #e5e7eb;
  border-radius: 0.25rem;
}

.hidden-input {
  display: none;
}

.dark .camera-hint,
.dark .status-text {
  color: #d1d5db;
}
</style>
