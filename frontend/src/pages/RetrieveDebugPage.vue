<script setup lang="ts">
import { computed, ref } from 'vue'
import RetrieveResultTable from '@/components/retrieve/RetrieveResultTable.vue'
import { retrieveDebug } from '@/api/retrieve'
import type { RetrieveDebugResponse } from '@/types/retrieve'

const query = ref('空调遥控器怎么装电池？')
const product = ref('')
const language = ref('zh')
const topK = ref(5)
const loading = ref(false)
const errorMessage = ref('')
const result = ref<RetrieveDebugResponse | null>(null)

const productOptions = [
  { label: '不指定', value: '' },
  { label: '空调 air_conditioner', value: 'air_conditioner' },
  { label: '电钻 drill', value: 'drill' },
  { label: '发电机 generator', value: 'generator' },
  { label: '相机 camera', value: 'camera' },
]

const hasResult = computed(() => result.value !== null)

async function handleRetrieve() {
  const trimmedQuery = query.value.trim()
  if (!trimmedQuery || loading.value) return

  loading.value = true
  errorMessage.value = ''

  try {
    result.value = await retrieveDebug({
      query: trimmedQuery,
      product: product.value || null,
      language: language.value || null,
      top_k: topK.value,
    })
  } catch (error: any) {
    errorMessage.value =
      error?.response?.data?.detail ||
      error?.message ||
      '检索调试请求失败，请检查后端 /api/hybrid_retrieve。'
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="retrieve-page">
    <el-card shadow="never" class="query-card">
      <template #header>
        <div class="page-card-header">
          <span>检索调试页</span>
          <el-tag type="primary" effect="plain">BM25 / Vector / RRF / Reranker</el-tag>
        </div>
      </template>

      <el-form label-width="90px">
        <el-form-item label="Query">
          <el-input
            v-model="query"
            type="textarea"
            :rows="3"
            placeholder="请输入要调试的检索问题"
          />
        </el-form-item>

        <div class="form-row">
          <el-form-item label="Product">
            <el-select v-model="product" placeholder="选择产品，可不选">
              <el-option
                v-for="item in productOptions"
                :key="item.value"
                :label="item.label"
                :value="item.value"
              />
            </el-select>
          </el-form-item>

          <el-form-item label="Language">
            <el-radio-group v-model="language">
              <el-radio-button label="zh">zh</el-radio-button>
              <el-radio-button label="en">en</el-radio-button>
              <el-radio-button label="">不指定</el-radio-button>
            </el-radio-group>
          </el-form-item>

          <el-form-item label="Top K">
            <el-input-number v-model="topK" :min="1" :max="20" />
          </el-form-item>
        </div>

        <el-form-item>
          <el-button type="primary" :loading="loading" @click="handleRetrieve">
            开始检索调试
          </el-button>
        </el-form-item>
      </el-form>

      <el-alert
        v-if="errorMessage"
        class="mt-12"
        type="error"
        show-icon
        :title="errorMessage"
      />
    </el-card>

    <el-tabs v-if="hasResult && result" type="border-card" class="result-tabs">
      <el-tab-pane label="BM25 关键词检索">
        <RetrieveResultTable
          title="BM25 关键词检索结果"
          :items="result.bm25_results"
          score-field="bm25_score"
        />
      </el-tab-pane>
      <el-tab-pane label="Vector 向量检索">
        <RetrieveResultTable
          title="Vector 向量检索结果"
          :items="result.vector_results"
          score-field="vector_score"
        />
      </el-tab-pane>
      <el-tab-pane label="RRF 融合排序">
        <RetrieveResultTable
          title="RRF 融合排序结果"
          :items="result.ranked_results"
          score-field="rrf_score"
        />
      </el-tab-pane>
      <el-tab-pane label="Reranker 精排">
        <RetrieveResultTable
          title="Reranker 精排结果"
          :items="result.reranked_results"
          score-field="rerank_score"
        />
      </el-tab-pane>
    </el-tabs>

    <el-empty v-else description="输入 query 后，查看不同检索阶段的结果差异" />
  </div>
</template>

<style scoped>
.retrieve-page {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.query-card {
  width: 100%;
}

.page-card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
}

.form-row {
  display: grid;
  grid-template-columns: minmax(220px, 280px) minmax(220px, 1fr) 220px;
  gap: 12px;
}

.form-row :deep(.el-form-item) {
  margin-bottom: 18px;
}

.form-row :deep(.el-select) {
  width: 100%;
}

.result-tabs {
  background: #ffffff;
}

.mt-12 {
  margin-top: 12px;
}

@media (max-width: 980px) {
  .form-row {
    grid-template-columns: 1fr;
  }
}
</style>
