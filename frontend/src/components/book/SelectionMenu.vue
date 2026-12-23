<template>
  <div
    id="selection-menu"
    class="selection-menu"
    :style="{ top: `${selectionPosition.top}px`, left: `${selectionPosition.left}px` }"
    ref="selectionMenuRef"
  >
    <button @click="$emit('highlight-selection', 'yellow')" title="高亮标记">
      <i class="fas fa-highlighter text-yellow-500"></i>
    </button>
    <button @click="$emit('add-note-to-selection')" title="添加笔记">
      <i class="fas fa-sticky-note text-blue-500"></i>
    </button>
    <button @click="copyText" title="复制文本">
      <i class="fas fa-copy text-gray-500"></i>
    </button>
    <button @click="$emit('search-selection')" title="询问AI">
      <i class="fas fa-robot"></i>
    </button>
  </div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount } from 'vue';

defineProps({
  selectionPosition: {
    type: Object,
    required: true
  }
});

const emit = defineEmits([
  'highlight-selection',
  'add-note-to-selection',
  'search-selection',
  'close-menu'
]);

const selectionMenuRef = ref(null);

function copyText() {
  const selection = window.getSelection();
  const text = selection?.toString().trim();
  if (!text) return;
  navigator.clipboard.writeText(text).finally(() => {
    emit('close-menu');
  });
}

function handleDocumentPointer(event) {
  if (selectionMenuRef.value && !selectionMenuRef.value.contains(event.target)) {
    emit('close-menu');
  }
}

onMounted(() => {
  // 使用 mousedown，避免选区 mouseup 之后紧跟着的 click 立刻把菜单关掉
  document.addEventListener('mousedown', handleDocumentPointer);
});

onBeforeUnmount(() => {
  document.removeEventListener('mousedown', handleDocumentPointer);
});
</script>

<style scoped>
.selection-menu {
  position: absolute;
  background-color: white;
  border-radius: 8px;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.2);
  display: flex;
  padding: 6px;
  z-index: 1000;
}

.selection-menu button {
  width: 36px;
  height: 36px;
  border-radius: 4px;
  margin: 0 2px;
  background: transparent;
  border: none;
  cursor: pointer;
}

.selection-menu button:hover {
  background-color: rgba(0, 0, 0, 0.05);
}

.dark .selection-menu {
  background-color: #1f2937;
}

.dark .selection-menu button:hover {
  background-color: rgba(255, 255, 255, 0.1);
}
</style>
