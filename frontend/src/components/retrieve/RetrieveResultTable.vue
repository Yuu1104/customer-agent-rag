<script setup lang="ts">
import ImageGallery from '@/components/evidence/ImageGallery.vue'
import type { RetrieveDebugItem } from '@/types/retrieve'

const props = defineProps<{
  title: string
  items: RetrieveDebugItem[]
  scoreField?: 'score' | 'bm25_score' | 'vector_score' | 'rrf_score' | 'rerank_score'
}>()

function formatScore(value?: number | null) {
  if (value === null || value === undefined) return '-'
  return Number(value).toFixed(4)
}

function metadataText(item: RetrieveDebugItem, key: string) {
  const value = item.metadata?.[key]
  return value === undefined || value === null || value === '' ? 'unknown' : String(value)
}

function getScore(item: RetrieveDebugItem) {
  return item[props.scoreField || 'score']
}

function getImagePaths(item: RetrieveDebugItem) {
  const raw = item.metadata?.image_paths || item.metadata?.imagePaths
  return Array.isArray(raw) ? raw.filter((path): path is string => typeof path === 'string') : []
}
</script>

<template>
  <el-card class="result-card" shadow="never">
    <template #header>
      <div class="result-header">
        <span>{{ title }}</span>
        <el-tag type="info" effect="plain">{{ items?.length || 0 }} 条</el-tag>
      </div>
    </template>

    <el-empty v-if="!items?.length" description="暂无结果" />

    <el-table v-else :data="items" border size="small" height="420">
      <el-table-column label="#" type="index" width="48" />
      <el-table-column label="chunk_id" min-width="170">
        <template #default="scope">
          <span class="mono">{{ scope.row.chunk_id }}</span>
        </template>
      </el-table-column>
      <el-table-column label="手册/章节" min-width="190">
        <template #default="scope">
          <div>{{ metadataText(scope.row, 'manual_name') }}</div>
          <div class="sub">{{ metadataText(scope.row, 'section_title') }}</div>
        </template>
      </el-table-column>
      <el-table-column label="分数" width="98">
        <template #default="scope">
          <el-tag size="small" type="success">
            {{ formatScore(getScore(scope.row)) }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="文本与图片证据" min-width="360">
        <template #default="scope">
          <div class="text-preview">{{ scope.row.text }}</div>
          <ImageGallery :image-paths="getImagePaths(scope.row)" />
        </template>
      </el-table-column>
    </el-table>
  </el-card>
</template>

<style scoped>
.result-card {
  margin-bottom: 12px;
}

.result-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
}

.mono {
  font-family: Consolas, monospace;
  font-size: 12px;
}

.sub {
  color: #64748b;
  font-size: 12px;
  margin-top: 4px;
}

.text-preview {
  max-height: 150px;
  overflow: auto;
  line-height: 1.65;
  color: #334155;
  white-space: pre-wrap;
}
</style>
