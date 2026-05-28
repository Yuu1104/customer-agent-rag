<script setup lang="ts">
import ImageGallery from './ImageGallery.vue'
import type { ChatSource } from '@/types/chat'

defineProps<{
  sources: ChatSource[]
}>()

function metadataText(source: ChatSource, key: string) {
  const value = source.metadata?.[key]
  return value === undefined || value === null || value === '' ? 'unknown' : String(value)
}

function formatScore(value?: number | null) {
  if (value === null || value === undefined) return '-'
  return Number(value).toFixed(4)
}

function imagePaths(source: ChatSource) {
  const raw = source.metadata?.image_paths || source.metadata?.imagePaths
  return Array.isArray(raw) ? raw.filter((path): path is string => typeof path === 'string') : []
}
</script>

<template>
  <section class="info-panel source-panel retrieval-card animate-slide-up delay-200">
    <div class="panel-title-row">
      <h3>检索证据 Sources</h3>
      <el-tag type="primary" effect="plain">{{ sources?.length || 0 }} 条</el-tag>
    </div>

    <el-empty v-if="!sources?.length" description="暂无证据" />
    <el-collapse v-else accordion>
      <el-collapse-item v-for="(source, index) in sources" :key="source.chunk_id || index" :name="index">
        <template #title>
          <span class="source-title">
            {{ index + 1 }}. {{ metadataText(source, 'manual_name') }}
            <el-tag size="small" type="success">
              rerank {{ formatScore(source.rerank_score) }}
            </el-tag>
          </span>
        </template>

        <div class="source-meta">
          <span>chunk_id: {{ source.chunk_id }}</span>
          <span>section: {{ metadataText(source, 'section_title') }}</span>
          <span>source: {{ source.source || metadataText(source, 'source') }}</span>
          <span>rrf: {{ formatScore(source.rrf_score) }}</span>
        </div>
        <p class="source-text">{{ source.text }}</p>
        <ImageGallery :image-paths="imagePaths(source)" />
      </el-collapse-item>
    </el-collapse>
  </section>
</template>
