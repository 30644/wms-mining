<template>
  <div class="procurement-create">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>{{ isEdit ? '编辑采购需求' : '新增采购需求' }}</span>
          <div>
            <el-button @click="handleBack">返回</el-button>
            <el-button v-if="showSave" type="primary" @click="handleSave">保存草稿</el-button>
            <el-button v-if="showSubmit" type="success" @click="handleSubmit">提交审批</el-button>
          </div>
        </div>
      </template>
      <el-form :model="form" :rules="rules" ref="formRef" label-width="100px">
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="物料" prop="material_id">
              <el-input
                ref="materialInputRef"
                v-model="materialDisplay"
                placeholder="点击搜索物料"
                readonly
                clearable
                @clear="handleClearMaterial"
                @click="handleOpenMaterialDialog"
              >
                <template #prefix>
                  <el-icon><Search /></el-icon>
                </template>
              </el-input>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="申请数量" prop="quantity">
              <el-input-number v-model="form.quantity" :min="1" :step="1" controls-position="right" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="规格型号">
              <el-input v-model="form.specification" disabled />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="单位">
              <el-input v-model="form.unit" disabled />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="紧急程度" prop="urgency_level">
              <el-select v-model="form.urgency_level" placeholder="请选择" style="width: 100%">
                <el-option label="普通" value="normal" />
                <el-option label="紧急" value="urgent" />
                <el-option label="非常紧急" value="very_urgent" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="用途说明" prop="reason">
          <el-input v-model="form.reason" type="textarea" :rows="3" placeholder="请输入采购用途说明" />
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 物料搜索对话框（复用领料申请模式） -->
    <el-dialog v-model="showMaterialDialog" title="搜索物料" width="750px" destroy-on-close>
      <el-form :inline="true">
        <el-form-item label="关键词">
          <el-input v-model="searchKeyword" placeholder="物料编码 / 名称" clearable @keyup.enter="handleSearchMaterial" style="width: 200px" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearchMaterial">
            <el-icon style="vertical-align: middle; margin-right: 4px;"><Search /></el-icon>搜索
          </el-button>
        </el-form-item>
      </el-form>
      <el-table :data="searchResult" v-loading="searchLoading" border stripe highlight-current-row @row-click="handleSelectMaterial">
        <el-table-column prop="code" label="物料编码" width="120" />
        <el-table-column prop="name" label="物料名称" min-width="150" />
        <el-table-column prop="specification" label="规格型号" width="120" />
        <el-table-column prop="unit" label="单位" width="60" />
      </el-table>
      <div style="margin-top: 10px; text-align: center; color: #909399; font-size: 13px;" v-if="!searchLoading && searchResult.length === 0 && searched">
        未找到匹配的物料
      </div>
    </el-dialog>
  </div>
</template>

<script>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { Search } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { procurementAPI, materialAPI } from '@/api/services'

export default {
  name: 'ProcurementCreate',
  components: { Search },
  setup() {
    const router = useRouter()
    const route = useRoute()
    const formRef = ref()
    const materialInputRef = ref()
    const isEdit = ref(false)
    const selectedMaterial = ref(null)
    const requestId = ref(null)

    // 物料搜索对话框
    const showMaterialDialog = ref(false)
    const searchKeyword = ref('')
    const searchResult = ref([])
    const searchLoading = ref(false)
    const searched = ref(false)

    const form = reactive({
      material_id: '',
      quantity: 1,
      specification: '',
      unit: '',
      reason: '',
      urgency_level: 'normal'
    })

    const materialDisplay = computed({
      get: () => {
        if (!form.material_id) return ''
        const m = selectedMaterial.value
        return m ? `${m.code} - ${m.name}` : ''
      },
      set: () => {}
    })

    const showSave = computed(() => !isEdit.value)
    const showSubmit = computed(() => !isEdit.value)

    const rules = {
      material_id: [{ required: true, message: '请选择物料', trigger: 'change' }],
      quantity: [{ required: true, message: '请输入数量', trigger: 'blur' }],
      reason: [{ required: true, message: '请输入用途说明', trigger: 'blur' }]
    }

    const handleSearchMaterial = async () => {
      searchLoading.value = true
      searched.value = true
      try {
        const params = { page: 1, page_size: 50 }
        if (searchKeyword.value.trim()) {
          params.search = searchKeyword.value.trim()
        }
        const res = await materialAPI.list(params)
        searchResult.value = (res.data?.list || []).map(m => ({ ...m, _aiMatched: false }))
      } catch (error) {
        console.error(error)
        searchResult.value = []
      } finally {
        searchLoading.value = false
      }
    }

    const handleSelectMaterial = (row) => {
      form.material_id = row.id
      selectedMaterial.value = row
      form.specification = row.specification || ''
      form.unit = row.unit || ''
      showMaterialDialog.value = false
    }

    const handleClearMaterial = () => {
      form.material_id = ''
      selectedMaterial.value = null
      form.specification = ''
      form.unit = ''
    }

    const handleOpenMaterialDialog = () => {
      searchKeyword.value = ''
      searched.value = false
      searchResult.value = []
      showMaterialDialog.value = true
    }

    const handleBack = () => { router.back() }

    const handleSave = async () => {
      try {
        await formRef.value.validate()
        const payload = {
          material_id: form.material_id,
          quantity: form.quantity,
          reason: form.reason,
          urgency_level: form.urgency_level
        }
        if (isEdit.value && requestId.value) {
          await procurementAPI.update(requestId.value, payload)
          ElMessage.success('保存成功')
        } else {
          const res = await procurementAPI.create(payload)
          requestId.value = res.data?.id
          ElMessage.success('草稿保存成功')
        }
        router.push('/procurement')
      } catch (error) {
        if (error !== 'cancel') {
          console.error(error)
          ElMessage.error('保存失败')
        }
      }
    }

    const handleSubmit = async () => {
      try {
        await formRef.value.validate()
        const payload = {
          material_id: form.material_id,
          quantity: form.quantity,
          reason: form.reason,
          urgency_level: form.urgency_level
        }
        let id = requestId.value
        if (!id) {
          const res = await procurementAPI.create(payload)
          id = res.data?.id
        } else if (isEdit.value) {
          await procurementAPI.update(id, payload)
        }
        await procurementAPI.submit(id)
        ElMessage.success('提交审批成功')
        router.push('/procurement')
      } catch (error) {
        if (error !== 'cancel') {
          console.error(error)
          ElMessage.error('提交失败')
        }
      }
    }

    onMounted(async () => {
      if (route.query.id) {
        isEdit.value = true
        requestId.value = route.query.id
        try {
          const res = await procurementAPI.getDetail(route.query.id)
          const data = res.data
          form.material_id = data.material_id
          form.quantity = data.quantity
          form.specification = data.specification || ''
          form.unit = data.unit || ''
          form.reason = data.reason || ''
          form.urgency_level = data.urgency_level || 'normal'
          selectedMaterial.value = {
            id: data.material_id,
            code: data.material_code,
            name: data.material_name,
            specification: data.specification,
            unit: data.unit
          }
        } catch (error) {
          console.error('加载采购需求详情失败', error)
        }
      }
    })

    return {
      formRef, materialInputRef, isEdit, form, rules, materialDisplay,
      showSave, showSubmit,
      showMaterialDialog, searchKeyword, searchResult, searchLoading, searched,
      handleSearchMaterial, handleSelectMaterial, handleClearMaterial, handleOpenMaterialDialog,
      handleBack, handleSave, handleSubmit
    }
  }
}
</script>

<style scoped>
.card-header { display: flex; justify-content: space-between; align-items: center; }
</style>
