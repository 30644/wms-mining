<template>
  <div class="system-config">
    <el-card>
      <template #header><span>系统参数</span></template>
      <el-form label-width="180px" v-loading="loading" style="max-width: 650px">
        <el-form-item v-for="(desc, key) in descriptions" :key="key" :label="desc">
          <el-input v-model="form[key]" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSave" :loading="saving">保存配置</el-button>
          <el-button @click="loadData">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import service from '@/api/services'

export default {
  name: 'SystemConfig',
  setup() {
    const loading = ref(false)
    const saving = ref(false)
    const form = reactive({})
    const descriptions = ref({})

    const loadData = async () => {
      loading.value = true
      try {
        const res = await service.get('/api/system-config')
        if (res.code === 0) {
          Object.assign(form, res.data.items || {})
          descriptions.value = res.data.descriptions || {}
        }
      } catch (e) { console.error(e) }
      finally { loading.value = false }
    }

    const handleSave = async () => {
      saving.value = true
      try {
        const items = Object.entries(form).map(([k, v]) => ({ config_key: k, config_value: String(v) }))
        await service.put('/api/system-config', { items })
        ElMessage.success('系统参数已保存')
      } catch (e) {
        ElMessage.error(e?.message || '保存失败')
      } finally { saving.value = false }
    }

    onMounted(loadData)
    return { loading, saving, form, descriptions, loadData, handleSave }
  }
}
</script>
