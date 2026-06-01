<template>
  <div class="repair-kit-form-page">
    <el-card>
      <template #header>
        <span>{{ isEdit ? '编辑维修包' : '创建维修包' }}</span>
      </template>

      <el-form :model="form" label-width="120px" :disabled="saving">
        <el-form-item label="维修包名称" required>
          <el-input v-model="form.name" placeholder="如：电机维护包" maxlength="100" />
        </el-form-item>
        <el-form-item label="适用设备">
          <el-input v-model="form.applicable_equipment" placeholder="如：渣浆泵 / 破碎机" maxlength="200" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="form.description" type="textarea" :rows="3" />
        </el-form-item>

        <el-divider>物料明细</el-divider>

        <el-alert v-if="!form.items.length" title="请至少添加一个物料" type="warning" show-icon :closable="false" class="mb-16" />

        <el-table :data="form.items" border stripe>
          <el-table-column label="物料" min-width="240">
            <template #default="{ row, $index }">
              <el-select
                v-model="row.material_id"
                filterable
                remote
                reserve-keyword
                placeholder="搜索物料名称或编码"
                :remote-method="(q) => searchMaterial(q, $index)"
                :loading="row.searching"
                style="width:100%"
                @change="(id) => onMaterialChange(id, $index)"
              >
                <el-option
                  v-for="m in row.materialOptions"
                  :key="m.id"
                  :label="`${m.code} - ${m.name}`"
                  :value="m.id"
                >
                  <span>{{ m.code }} - {{ m.name }}</span>
                  <span class="ml-8 text-muted">{{ m.specification }}</span>
                </el-option>
              </el-select>
            </template>
          </el-table-column>
          <el-table-column prop="specification" label="规格" width="120">
            <template #default="{ row }">{{ row.specification || '-' }}</template>
          </el-table-column>
          <el-table-column prop="unit" label="单位" width="60" />
          <el-table-column label="数量" width="120">
            <template #default="{ row }">
              <el-input-number v-model="row.quantity" :min="0.01" :step="1" :precision="2" style="width:100px" controls-position="right" />
            </template>
          </el-table-column>
          <el-table-column label="备注" width="160">
            <template #default="{ row }">
              <el-input v-model="row.remark" placeholder="备注" />
            </template>
          </el-table-column>
          <el-table-column label="操作" width="60" fixed="right">
            <template #default="{ $index }">
              <el-button link type="danger" size="small" @click="removeItem($index)">删除</el-button>
            </template>
          </el-table-column>
        </el-table>

        <el-button type="primary" plain class="mt-16" @click="addItem">+ 添加物料</el-button>
      </el-form>

      <div class="form-footer">
        <el-button @click="$router.back()">取消</el-button>
        <el-button type="primary" :loading="saving" @click="handleSubmit">{{ isEdit ? '保存' : '创建' }}</el-button>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { repairKitAPI, materialAPI } from '@/api/services'

const route = useRoute()
const router = useRouter()
const isEdit = !!route.params.id
const saving = ref(false)

const form = reactive({
  name: '',
  description: '',
  applicable_equipment: '',
  items: [],
})

function createMaterialRow() {
  return {
    material_id: null,
    quantity: 1,
    remark: '',
    specification: '',
    unit: '',
    materialOptions: [],
    searching: false,
  }
}

function addItem() {
  form.items.push(createMaterialRow())
}

function removeItem(index) {
  form.items.splice(index, 1)
}

async function searchMaterial(query, index) {
  const row = form.items[index]
  if (!query) {
    row.materialOptions = []
    return
  }
  row.searching = true
  try {
    const res = await materialAPI.list({ keyword: query, page: 1, page_size: 20 })
    row.materialOptions = res.data?.list || []
  } catch (_) {
    row.materialOptions = []
  } finally {
    row.searching = false
  }
}

function onMaterialChange(id, index) {
  const row = form.items[index]
  const selected = row.materialOptions.find(m => m.id === id)
  if (selected) {
    row.specification = selected.specification
    row.unit = selected.unit
  }
}

async function handleSubmit() {
  if (!form.name || !form.name.trim()) {
    ElMessage.warning('请输入维修包名称')
    return
  }
  if (!form.items.length) {
    ElMessage.warning('请至少添加一个物料')
    return
  }
  for (const item of form.items) {
    if (!item.material_id) {
      ElMessage.warning('请选择物料')
      return
    }
  }

  saving.value = true
  try {
    const payload = {
      name: form.name.trim(),
      description: form.description || null,
      applicable_equipment: form.applicable_equipment || null,
      items: form.items.map(item => ({
        material_id: item.material_id,
        quantity: item.quantity,
        remark: item.remark || null,
      })),
    }

    if (isEdit) {
      await repairKitAPI.update(route.params.id, payload)
      ElMessage.success('更新成功')
    } else {
      await repairKitAPI.create(payload)
      ElMessage.success('创建成功')
    }
    router.push('/repair-kit/list')
  } catch (e) {
    ElMessage.error((isEdit ? '更新' : '创建') + '失败: ' + e.message)
  } finally {
    saving.value = false
  }
}

// 编辑模式加载数据
async function loadKitDetail() {
  if (!isEdit) return
  try {
    const res = await repairKitAPI.getDetail(route.params.id)
    const data = res.data
    form.name = data.name || ''
    form.description = data.description || ''
    form.applicable_equipment = data.applicable_equipment || ''
    form.items = (data.items || []).map(item => ({
      material_id: item.material_id,
      quantity: item.quantity,
      remark: item.remark || '',
      specification: item.specification || '',
      unit: item.unit || '',
      materialOptions: [{
        id: item.material_id,
        code: item.material_code,
        name: item.material_name,
        specification: item.specification,
        unit: item.unit,
      }],
      searching: false,
    }))
  } catch (e) {
    ElMessage.error('加载维修包详情失败: ' + e.message)
  }
}

onMounted(() => {
  addItem() // 默认一行
  loadKitDetail()
})
</script>

<style scoped>
.repair-kit-form-page { max-width: 960px; }
.form-footer { margin-top: 24px; display: flex; justify-content: flex-end; gap: 12px; }
.mb-16 { margin-bottom: 16px; }
.mt-16 { margin-top: 16px; }
.ml-8 { margin-left: 8px; }
.text-muted { color: #999; }
</style>
