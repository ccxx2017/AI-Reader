import { createWorker } from 'tesseract.js';
import api from './api';

let workerPromise = null;

async function getWorker() {
  if (!workerPromise) {
    workerPromise = createWorker('chi_sim+eng');
  }
  return workerPromise;
}

function cleanupOcrText(text) {
  return (text || '')
    .replace(/([\u4e00-\u9fff])[ \t]+(?=[\u4e00-\u9fff])/g, '$1')
    .replace(/[ \t]+([。，、；：！？）》」』])/g, '$1')
    .replace(/([。！？])[ \t]+/g, '$1\n')
    .replace(/[ \t]+\n/g, '\n')
    .replace(/\n{3,}/g, '\n\n')
    .trim();
}

async function recognizeLocally(imageFile) {
  const worker = await getWorker();
  const result = await worker.recognize(imageFile);
  const text = cleanupOcrText(result?.data?.text || '');
  if (!text) {
    throw { message: '本地识别没有得到文字，请换一张更清晰的页面图片。', code: 'OCR_EMPTY' };
  }
  return { text, source: 'tesseract' };
}

async function recognizeWithBackend(imageFile) {
  const formData = new FormData();
  const filename = imageFile.name || 'capture.jpg';
  formData.append('image', imageFile, filename);

  return api.post('/ocr/recognize', formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  });
}

export const ocrService = {
  async recognizeImage(imageFile) {
    try {
      const result = await recognizeWithBackend(imageFile);
      if (result?.text) {
        return { ...result, text: cleanupOcrText(result.text) };
      }
    } catch (error) {
      const shouldFallback =
        error?.code === 'AI_NOT_CONFIGURED' ||
        error?.code === 'NETWORK_ERROR' ||
        error?.message?.includes('无法连接');
      if (!shouldFallback) {
        throw error;
      }
    }

    return recognizeLocally(imageFile);
  },

  recognizeCapturedImage(imageBlob) {
    return this.recognizeImage(imageBlob);
  }
};

export default ocrService;
