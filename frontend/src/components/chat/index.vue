<template>
  <!-- 右侧AI助手聊天面板 -->
  <div id="chat-panel" class="chat-panel">
    <div class="chat-card">
      <!-- 顶部控制栏 -->
      <ChatHeader @open-settings="openSettingsPanel" />
      
      <!-- 聊天内容区域 -->
      <ChatMessages 
        :messages="messages" 
        :isThinking="isThinking"
        :isMessageCollapsed="isMessageCollapsed"
        :isLongMessage="isLongMessage"
        @toggle-message-collapse="toggleMessageCollapse"
        @toggle-favorite="toggleFavorite"
        @explain-simpler="explainSimpler"
        @explain-detailed="explainDetailed"
        ref="chatContainer"
      />
      
      <!-- 智能提问建议 -->
      <QuestionSuggestions 
        :showSuggestions="showSuggestions" 
        :questionSuggestions="questionSuggestions"
        :relatedHistoryQuestions="relatedHistoryQuestions"
        @toggle-suggestions="toggleSuggestions"
        @use-suggestion="useQuestionSuggestion"
      />
      
      <!-- 学习辅助工具 -->
      <LearningTools 
        :showTools="showTools"
        @toggle-tools="toggleTools"
        @generate-concept-map="generateConceptMap"
        @generate-study-cards="generateStudyCards"
        @generate-summary="generateSummary"
        @show-progress-stats="showProgressStats"
      />
      
      <!-- 底部输入区域 -->
      <ChatInput 
        v-model:userInput="userInput" 
        @send-message="sendMessage" 
        @open-file-upload="openFileUpload"
        @toggle-voice-input="toggleVoiceInput"
        @open-drawing-tool="openDrawingTool"
        @open-camera-upload="openCameraUpload"
        :isVoiceInputActive="isVoiceInputActive"
      />
    </div>
  </div>
  
  <!-- 个性化设置面板 -->
  <SettingsPanel 
    v-if="showSettingsPanel" 
    :settings="aiSettings"
    @close="closeSettingsPanel" 
    @save="saveSettings"
  />
  
  <!-- 绘图工具面板 -->
  <DrawingTool 
    v-if="showDrawingTool" 
    @close="closeDrawingTool" 
    @submit="submitDrawing"
  />
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount, nextTick, computed } from 'vue';
import ChatHeader from './ChatHeader.vue';
import ChatMessages from './ChatMessages.vue';
import QuestionSuggestions from './QuestionSuggestions.vue';
import LearningTools from './LearningTools.vue';
import ChatInput from './ChatInput.vue';
import SettingsPanel from './SettingsPanel.vue';
import DrawingTool from './DrawingTool.vue';
import { useBookStore } from '../../store/modules/book';
import { useEventBus } from '../../composables/useEventBus';
import chatService from '../../services/chatService';

const bookStore = useBookStore();
const eventBus = useEventBus();

const messages = ref([
  {
    id: 1,
    type: 'system',
    content: '你好！我是你的AI阅读助手。你可以先阅读示例页面，或在左侧拍照/上传书籍页面，然后向我提问。',
    timestamp: Date.now()
  }
]);

const isThinking = ref(false);

// 用户输入
const userInput = ref('');

// 问题建议控制
const showSuggestions = ref(true);

// 学习工具控制
const showTools = ref(false);

// 消息折叠控制
const isMessageCollapsed = ref(true);
const isLongMessage = ref(true);

// 多模态输入控制
const isVoiceInputActive = ref(false);
const showDrawingTool = ref(false);

// 设置面板控制
const showSettingsPanel = ref(false);

// AI设置
const aiSettings = ref({
  responseLength: 'balanced', // 'concise', 'balanced', 'detailed'
  tonality: 'professional', // 'friendly', 'professional', 'academic'
  includeCitations: true,
  autoSuggestQuestions: true,
  notifyBookmarkReferences: true,
  notifyNoteReferences: true,
  theme: 'auto' // 'light', 'dark', 'auto'
});

// 聊天容器引用
const chatContainer = ref(null);

// 问题建议列表
const questionSuggestions = computed(() => {
  if (bookStore.contentSource === 'captured') {
    return [
      { text: '这一页的主要内容是什么？', level: 'basic' },
      { text: '请解释这一页里的关键概念。', level: 'advanced' },
      { text: '这一页有哪些值得记住的要点？', level: 'advanced' }
    ];
  }
  return [
    { text: '深度学习适用于哪些领域？', level: 'basic' },
    { text: '神经网络的激活函数有什么作用？', level: 'advanced' },
    { text: '请用更简单的话解释当前页面。', level: 'basic' }
  ];
});

const relatedHistoryQuestions = computed(() => {
  return messages.value
    .filter(msg => msg.type === 'user')
    .slice(-3)
    .map(msg => msg.content);
});

// 打开个性化设置面板
function openSettingsPanel() {
  showSettingsPanel.value = true;
}

// 关闭个性化设置面板
function closeSettingsPanel() {
  showSettingsPanel.value = false;
}

// 保存设置
function saveSettings() {
  closeSettingsPanel();
  // 这里可以添加保存设置的逻辑
}

// 折叠/展开消息
function toggleMessageCollapse() {
  isMessageCollapsed.value = !isMessageCollapsed.value;
}

// 收藏/取消收藏消息
function toggleFavorite() {
  // 找到当前选中的消息（这里简化为最后一条AI消息）
  const assistantMessages = messages.value.filter(msg => msg.type === 'assistant');
  if (assistantMessages.length > 0) {
    const lastMessage = assistantMessages[assistantMessages.length - 1];
    lastMessage.favorited = !lastMessage.favorited;
    
    // 使用一个临时变量来存储消息，以确保视图更新
    const tempMessages = [...messages.value];
    messages.value = tempMessages;
    
    // 如果收藏，显示提示
    if (lastMessage.favorited) {
      // 这里可以添加收藏成功的提示
      console.log('消息已收藏');
    }
  }
}

// 解释调节功能
function explainSimpler() {
  sendPreparedMessage('请用更简单的语言解释刚才的内容。', 'simple');
}

function explainDetailed() {
  sendPreparedMessage('请更详细地解释刚才的内容，并补充例子。', 'detailed');
}

// 使用问题建议
function useQuestionSuggestion(question) {
  userInput.value = question;
  sendMessage();
}

// 学习辅助工具功能
function generateConceptMap() {
  console.log('生成概念图谱');
}

function generateStudyCards() {
  console.log('生成学习卡片');
}

function generateSummary() {
  console.log('生成学习概要');
}

function showProgressStats() {
  console.log('显示学习统计');
}

// 多模态交互功能
function openFileUpload() {
  // 触发文件上传对话框
  document.getElementById('file-upload').click();
}

function handleFileUpload(event) {
  const file = event.target.files[0];
  if (file) {
    console.log('上传文件:', file.name);
    // 这里可以添加文件处理逻辑
  }
}

function toggleVoiceInput() {
  isVoiceInputActive.value = !isVoiceInputActive.value;
}

function openDrawingTool() {
  showDrawingTool.value = true;
}

function closeDrawingTool() {
  showDrawingTool.value = false;
}

function submitDrawing() {
  console.log('提交绘图');
  closeDrawingTool();
  // 这里可以添加处理绘图的逻辑
}

function openCameraUpload() {
  console.log('打开相机上传');
}

function historyForApi() {
  return messages.value
    .filter(msg => msg.type === 'user' || msg.type === 'assistant')
    .slice(-10)
    .map(msg => ({
      role: msg.type === 'user' ? 'user' : 'assistant',
      content: msg.content
    }));
}

async function requestAssistantReply(message, style = 'balanced', selection = '', history = []) {
  isThinking.value = true;
  scrollToBottom();

  try {
    const result = await chatService.sendMessage({
      message,
      page_content: bookStore.currentPageContent,
      page_number: bookStore.currentPageIndex + 1,
      selection,
      history,
      style
    });

    messages.value.push({
      id: Date.now(),
      type: 'assistant',
      content: result.content || '这次没有得到有效回答，请换一种问法再试。',
      timestamp: Date.now(),
      favorited: false
    });
  } catch (error) {
    const detail = error?.error || error?.message || '问答失败，请稍后重试。';
    messages.value.push({
      id: Date.now(),
      type: 'assistant',
      content: detail,
      timestamp: Date.now(),
      favorited: false
    });
  } finally {
    isThinking.value = false;
    scrollToBottom();
  }
}

function sendMessage() {
  if (!userInput.value.trim() || isThinking.value) return;

  const currentInput = userInput.value.trim();
  const history = historyForApi();
  messages.value.push({
    id: Date.now(),
    type: 'user',
    content: currentInput,
    timestamp: Date.now()
  });
  userInput.value = '';
  requestAssistantReply(currentInput, 'balanced', '', history);
}

function sendPreparedMessage(message, style = 'balanced', selection = '') {
  if (!message.trim() || isThinking.value) return;
  const history = historyForApi();
  messages.value.push({
    id: Date.now(),
    type: 'user',
    content: message,
    timestamp: Date.now()
  });
  requestAssistantReply(message, style, selection, history);
}

// 滚动到底部
function scrollToBottom() {
  nextTick(() => {
    if (chatContainer.value) {
      const element = chatContainer.value.$el;
      element.scrollTop = element.scrollHeight;
    }
  });
}

// 智能提问建议控制
function toggleSuggestions() {
  showSuggestions.value = !showSuggestions.value;
}

// 学习工具控制
function toggleTools() {
  showTools.value = !showTools.value;
}

let stopAskAi = null;
let stopPageCaptured = null;

onMounted(() => {
  scrollToBottom();
  stopAskAi = eventBus.on('ask-ai', payload => {
    sendPreparedMessage(payload.message, 'balanced', payload.selection || '');
  });
  stopPageCaptured = eventBus.on('page-captured', page => {
    messages.value.push({
      id: Date.now(),
      type: 'system',
      content: `已载入新识别的第${bookStore.capturedPages.length}页。你可以直接问我这一页的内容。`,
      timestamp: Date.now()
    });
    if (page?.text) {
      scrollToBottom();
    }
  });
});

onBeforeUnmount(() => {
  if (stopAskAi) stopAskAi();
  if (stopPageCaptured) stopPageCaptured();
});
</script>

<style scoped>
.chat-panel {
  flex: 1;
  min-width: 300px;
  overflow: hidden;
}

.chat-card {
  height: 100%;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  background-color: white;
  border-radius: 0.5rem;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.dark .chat-card {
  background-color: #1f2937;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.3);
}
</style>
