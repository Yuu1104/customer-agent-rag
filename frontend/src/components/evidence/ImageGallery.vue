<script setup lang="ts">
const props = defineProps<{
  imagePaths?: string[]
}>()

function toImageUrl(path: string) {
  if (path.startsWith('http://') || path.startsWith('https://')) return path
  if (path.startsWith('/api/') || path.startsWith('/manual_images/')) {
    return `http://127.0.0.1:8000${path}`
  }

  const fileName = path.split(/[\\/]/).pop()
  return `http://127.0.0.1:8000/manual_images/${encodeURIComponent(fileName || path)}`
}
</script>

<template>
  <div v-if="props.imagePaths?.length" class="image-gallery">
    <div class="image-title">关联图片</div>
    <div class="image-grid">
      <el-image
        v-for="path in props.imagePaths"
        :key="path"
        :src="toImageUrl(path)"
        :preview-src-list="props.imagePaths.map(toImageUrl)"
        fit="cover"
        class="manual-image"
      >
        <template #error>
          <div class="image-error">图片不可访问</div>
        </template>
      </el-image>
    </div>
  </div>
</template>

<style scoped>
.image-gallery {
  margin-top: 10px;
}

.image-title {
  margin-bottom: 8px;
  color: #475569;
  font-size: 13px;
  font-weight: 600;
}

.image-grid {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.manual-image,
.image-error {
  width: 120px;
  height: 90px;
  border-radius: 6px;
}

.manual-image {
  border: 1px solid #dbe3ee;
  background: #f8fafc;
}

.image-error {
  display: flex;
  align-items: center;
  justify-content: center;
  color: #94a3b8;
  font-size: 12px;
  background: #f1f5f9;
}
</style>
