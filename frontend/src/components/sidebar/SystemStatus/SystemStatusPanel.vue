<template>
  <div class="system-status-panel">
    <h2 class="panel-title">
      <i class="fas fa-server server-icon"></i>
      系统状态
    </h2>
    
    <div class="camera-preview-container">
      <CameraPreview 
        @ocr-result="handleOcrResult"
        @ocr-status="handleOcrStatus"
      />
    </div>
    
    <div class="system-status-summary" 
        :class="systemStatusClass">
      <i class="fas status-icon" :class="systemStatusIcon"></i>
      <span class="status-message">{{systemStatusMessage}}</span>
    </div>
    
    <div class="status-components">
      <CameraStatus />
      <PageDetectionStatus />
      <AIProcessingStatus 
        :isProcessing="isAIProcessing"
        :progress="aiProcessProgress"
        :processingText="aiProcessingText"
      />
      <CapturedPagesStatus 
        :capturedPages="capturedPageItems"
        @jumpToPage="jumpToPage"
        @rescanPage="rescanPage"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue';
import CameraPreview from '../../ocr/CameraOCR.vue';
import CameraStatus from './CameraStatus.vue';
import PageDetectionStatus from './PageDetectionStatus.vue';
import AIProcessingStatus from './AIProcessingStatus.vue';
import CapturedPagesStatus from './CapturedPagesStatus.vue';
import { useBookStore } from '../../../store/modules/book';
import { useEventBus } from '../../../composables/useEventBus';

const bookStore = useBookStore();
const eventBus = useEventBus();

const isAIProcessing = ref(false);
const aiProcessProgress = ref(0);
const aiProcessingText = ref('');
const statusMessage = ref('系统正常运行中');

const capturedPageItems = computed(() => {
  return bookStore.capturedPages.map((page, index) => ({
    id: page.id,
    pageNumber: index + 1,
    capturedAt: page.capturedAt,
    isRecognized: Boolean(page.text),
    isRescanning: false,
    rescanProgress: 0
  }));
});

function handleOcrResult(result) {
  const text = typeof result === 'string' ? result : result?.text;
  if (!text) return;
  const page = bookStore.addCapturedPage(text, result?.source || 'ocr');
  eventBus.emit('page-captured', page);
  statusMessage.value = `已识别第${bookStore.capturedPages.length}页`;
}

function handleOcrStatus(status) {
  if (status?.ai === 'processing' || status?.page === 'detecting') {
    isAIProcessing.value = true;
    aiProcessProgress.value = status.ai === 'processing' ? 70 : 35;
    aiProcessingText.value = status.ai === 'processing' ? '正在识别文字...' : '正在检测页面...';
    statusMessage.value = '系统正在处理中';
    return;
  }

  if (status?.ai === 'error' || status?.page === 'error') {
    isAIProcessing.value = false;
    aiProcessProgress.value = 0;
    aiProcessingText.value = '';
    statusMessage.value = '识别失败，请重试';
    return;
  }

  if (status?.ai === 'done') {
    isAIProcessing.value = false;
    aiProcessProgress.value = 100;
    aiProcessingText.value = '完成处理';
    statusMessage.value = '页面识别完成';
    setTimeout(() => {
      aiProcessProgress.value = 0;
      aiProcessingText.value = '';
      statusMessage.value = bookStore.capturedPages.length
        ? `已捕获 ${bookStore.capturedPages.length} 页`
        : '系统正常运行中';
    }, 1200);
  }
}

const systemStatusClass = computed(() => {
  return isAIProcessing.value ? 'processing' : 'normal';
});

const systemStatusIcon = computed(() => {
  return isAIProcessing.value ? 'fa-cog fa-spin' : 'fa-check-circle';
});

const systemStatusMessage = computed(() => {
  return isAIProcessing.value ? '系统正在处理中' : statusMessage.value;
});

function jumpToPage(page) {
  const index = bookStore.capturedPages.findIndex(item => item.id === page.id);
  if (index !== -1) {
    bookStore.navigatePage(index);
  }
}

function rescanPage(page) {
  jumpToPage(page);
  statusMessage.value = '请重新拍照或上传该页图片';
}
</script>

<style scoped>
.system-status-panel {
  background-color: rgba(17, 24, 39, 0.3);
  padding: 0.75rem;
  border-radius: 0.5rem;
}

.panel-title {
  font-size: 1.125rem;
  font-weight: 600;
  margin-bottom: 0.75rem;
  display: flex;
  align-items: center;
}

.server-icon {
  color: #f97316;
  margin-right: 0.5rem;
}

.camera-preview-container {
  margin-bottom: 0.5rem;
}

.system-status-summary {
  margin-bottom: 0.75rem;
  padding: 0.375rem 0.625rem;
  border-radius: 0.375rem;
  display: flex;
  align-items: center;
}

.system-status-summary.processing {
  background-color: rgba(59, 130, 246, 0.2);
  color: #93c5fd;
}

.system-status-summary.normal {
  background-color: rgba(34, 197, 94, 0.2);
  color: #86efac;
}

.status-icon {
  margin-right: 0.375rem;
  font-size: 0.875rem;
}

.status-message {
  font-size: 0.75rem;
  font-weight: 500;
}

.status-components {
  display: flex;
  flex-direction: column;
  gap: 0.875rem;
}

:global(.dark) .system-status-panel {
  background-color: rgba(31, 41, 55, 0.3);
}
</style>
