<script setup lang="ts">
import { ref } from 'vue'
import { ElMessage } from 'element-plus'
import { UploadFilled } from '@element-plus/icons-vue'
import { uploadBatchCsv } from '@/api/batch'

const selectedFile = ref<File | null>(null)
const loading = ref(false)
const errorMessage = ref('')

function beforeUpload(file: File) {
  if (!file.name.toLowerCase().endsWith('.csv')) {
    ElMessage.error('只支持 CSV 文件')
    return false
  }

  selectedFile.value = file
  return false
}

async function handleUpload() {
  if (!selectedFile.value || loading.value) return

  loading.value = true
  errorMessage.value = ''

  try {
    const blob = await uploadBatchCsv(selectedFile.value)
    const url = window.URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = 'batch_result.csv'
    link.click()
    window.URL.revokeObjectURL(url)
    ElMessage.success('批量处理完成，结果已下载')
  } catch (error: any) {
    errorMessage.value =
      error?.response?.data?.detail ||
      error?.message ||
      '批量处理失败，请检查后端 /api/batch。'
  } finally {
    loading.value = false
  }
}

function downloadTemplate() {
  const content =
    'id,question\n1,空调遥控器怎么装电池？\n2,发电机无法启动，我应该检查哪些地方？\n3,What should I do if the drill charger indicator keeps flashing?\n'
  const blob = new Blob([content], { type: 'text/csv;charset=utf-8;' })
  const url = window.URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = 'batch_template.csv'
  link.click()
  window.URL.revokeObjectURL(url)
}
</script>

<template>
  <div class="batch-page">
    <el-card shadow="never">
      <template #header>
        <div class="page-card-header">
          <span>批量处理页</span>
          <el-tag type="primary" effect="plain">CSV Batch</el-tag>
        </div>
      </template>

      <el-alert
        type="info"
        :closable="false"
        title="上传包含 id, question 字段的 CSV，系统会逐条生成回答并下载结果 CSV。"
      />

      <div class="actions">
        <el-button @click="downloadTemplate">下载 CSV 模板</el-button>
      </div>

      <el-upload
        drag
        :auto-upload="false"
        :before-upload="beforeUpload"
        accept=".csv"
        class="upload"
      >
        <el-icon class="el-icon--upload"><UploadFilled /></el-icon>
        <div class="el-upload__text">将 CSV 文件拖到这里，或 <em>点击选择文件</em></div>
        <template #tip>
          <div class="el-upload__tip">CSV 必须包含 question 字段，建议包含 id 字段。</div>
        </template>
      </el-upload>

      <div v-if="selectedFile" class="file-info">已选择文件：{{ selectedFile.name }}</div>

      <div class="actions">
        <el-button
          type="primary"
          :disabled="!selectedFile"
          :loading="loading"
          @click="handleUpload"
        >
          开始批量处理并下载结果
        </el-button>
      </div>

      <el-alert
        v-if="errorMessage"
        class="mt-12"
        type="error"
        show-icon
        :title="errorMessage"
      />
    </el-card>

    <el-card shadow="never">
      <template #header>结果 CSV 字段说明</template>
      <el-table
        :data="[
          { field: 'id', meaning: '输入问题编号' },
          { field: 'question', meaning: '原始问题' },
          { field: 'answer', meaning: 'Agentic RAG 生成的客服回答' },
          { field: 'product', meaning: 'Router 判断的产品类型' },
          { field: 'language', meaning: 'Router 判断的语言' },
          { field: 'hallucination_risk', meaning: 'Verifier 判断的幻觉风险' },
          { field: 'error', meaning: '单条处理失败时的错误信息' },
        ]"
        border
        size="small"
      >
        <el-table-column prop="field" label="字段" width="180" />
        <el-table-column prop="meaning" label="含义" />
      </el-table>
    </el-card>
  </div>
</template>

<style scoped>
.batch-page {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.page-card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
}

.actions {
  margin-top: 16px;
}

.upload {
  margin-top: 16px;
}

.file-info {
  margin-top: 12px;
  color: #334155;
  font-size: 14px;
}

.mt-12 {
  margin-top: 12px;
}
</style>
