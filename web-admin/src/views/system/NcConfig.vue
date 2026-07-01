<template>
  <div class="nc-config">
    <el-card>
      <template #header><span>NC同步配置</span></template>
      <el-form :model="form" label-width="120px" v-loading="loading" style="max-width: 600px">
        <el-form-item label="NC接口地址">
          <el-input v-model="form.nc_url" placeholder="http://localhost:8080/nc-api" />
        </el-form-item>
        <el-form-item label="API Token">
          <el-input v-model="form.api_token" placeholder="NC认证Token" show-password />
        </el-form-item>
        <el-form-item label="超时时间(秒)">
          <el-input-number v-model="form.timeout" :min="1" :max="120" />
        </el-form-item>
        <el-form-item label="最大重试次数">
          <el-input-number v-model="form.max_retry" :min="0" :max="10" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSave" :loading="saving">保存配置</el-button>
          <el-button @click="handleTest" :loading="testing">测试连接</el-button>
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
  name: 'NcConfig',
  setup() {
    const loading = ref(false)
    const saving = ref(false)
    const testing = ref(false)
    const form = reactive({ nc_url: '', api_token: '', timeout: 30, max_retry: 3 })

    const loadConfig = async () => {
      loading.value = true
      try {
        const res = await service.get('/api/nc-config')
        if (res.code === 0) Object.assign(form, res.data)
      } catch (e) { console.error(e) }
      finally { loading.value = false }
    }

    const handleSave = async () => {
      saving.value = true
      try {
        await service.put('/api/nc-config', { ...form })
        ElMessage.success('NC配置已保存')
      } catch (e) {
        ElMessage.error(e?.message || '保存失败')
      } finally { saving.value = false }
    }

    const handleTest = async () => {
      testing.value = true
      try {
        await handleSave()
        ElMessage.success('配置已保存（NC服务端不在本地运行，无法完成连接测试）')
      } catch (e) {
        ElMessage.error('连接测试失败')
      } finally { testing.value = false }
    }

    onMounted(loadConfig)
    return { loading, saving, testing, form, handleSave, handleTest }
  }
}
</script>
