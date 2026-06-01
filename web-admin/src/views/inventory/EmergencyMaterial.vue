<template>
  <div class="emergency-material">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>应急物资管理</span>
          <el-button type="primary" @click="loadData">刷新</el-button>
        </div>
      </template>

      <!-- 统计卡片 -->
      <el-row :gutter="16" class="stat-row">
        <el-col :span="8">
          <el-statistic title="应急物资总数" :value="emergencyList.length" />
        </el-col>
        <el-col :span="8">
          <el-statistic title="低于阈值" :value="lowStockCount">
            <template #suffix>
              <el-tag type="danger" size="small" effect="plain">需补货</el-tag>
            </template>
          </el-statistic>
        </el-col>
        <el-col :span="8">
          <el-statistic title="库存正常" :value="emergencyList.length - lowStockCount" />
        </el-col>
      </el-row>

      <el-tabs v-model="tab" @tab-change="onTabChange">
        <el-tab-pane label="应急库存" name="stock">
          <TableScrollWrapper>
            <el-table :data="emergencyList" v-loading="loading" border stripe
            :row-class-name="rowClassName" :max-height="tableMaxHeight">
            <el-table-column prop="code" label="物料编码" width="120" />
            <el-table-column prop="name" label="物料名称" min-width="150" show-overflow-tooltip />
            <el-table-column prop="specification" label="规格型号" width="120" />
            <el-table-column prop="unit" label="单位" width="60" align="center" />
            <el-table-column label="库存数量" width="95" sortable>
              <template #default="{ row }">{{ row.stock_quantity ?? '-' }}</template>
            </el-table-column>
            <el-table-column label="应急阈值" width="100" align="center" prop="emergency_threshold" />
            <el-table-column label="状态" width="80" align="center">
              <template #default="{ row }">
                <el-tag :type="belowThreshold(row) ? 'danger' : 'success'" size="small" effect="plain" round>
                  {{ belowThreshold(row) ? '需补货' : '正常' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="仓库" width="100" show-overflow-tooltip>
              <template #default="{ row }">{{ row.warehouse_name || '-' }}</template>
            </el-table-column>
            <el-table-column label="库位" width="110" show-overflow-tooltip>
              <template #default="{ row }">{{ row.location_code || '-' }}</template>
            </el-table-column>
            <el-table-column label="操作" width="80" fixed="right" align="center">
              <template #default="{ row }">
                <el-button v-if="belowThreshold(row)" type="primary" link @click="handleProcess(row)">处理</el-button>
              </template>
            </el-table-column>
          </el-table>
          </TableScrollWrapper>
        </el-tab-pane>

        <el-tab-pane label="领用记录" name="records">
          <TableScrollWrapper>
            <el-table :data="recordList" v-loading="loadingRecords" border stripe empty-text="暂无应急物资领用记录" :max-height="tableMaxHeight">
            <el-table-column prop="outbound_no" label="出库单号" width="150" />
            <el-table-column prop="material_name" label="物料" min-width="120" />
            <el-table-column prop="quantity" label="数量" width="80" />
            <el-table-column prop="unit" label="单位" width="60" />
            <el-table-column prop="requester_name" label="领用人" width="90">
              <template #default="{ row }">{{ row.recipient_name || row.creator_name || '-' }}</template>
            </el-table-column>
            <el-table-column label="时间" width="170">
              <template #default="{ row }">{{ row.outbound_time || row.created_at }}</template>
            </el-table-column>
            <el-table-column label="事后审批" width="90" align="center">
              <template #default="{ row }">
                <el-tag v-if="row.needs_post_approval && !row.post_approved_at" type="warning" size="small">待审批</el-tag>
                <el-tag v-else-if="row.post_approved_at" type="success" size="small">已审批</el-tag>
                <span v-else>-</span>
              </template>
            </el-table-column>
          </el-table>
          </TableScrollWrapper>
        </el-tab-pane>
      </el-tabs>
    </el-card>

    <!-- 处理对话框 -->
    <el-dialog v-model="processVisible" title="处理应急物资" width="500px">
      <el-form label-width="100px">
        <el-form-item label="处理方式">
          <el-radio-group v-model="processForm.method">
            <el-radio label="purchase">生成采购计划</el-radio>
            <el-radio label="ignore">忽略</el-radio>
            <el-radio label="manual">手动处理</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="处理备注">
          <el-input v-model="processForm.remark" type="textarea" :rows="3" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="processVisible = false">取消</el-button>
        <el-button type="primary" @click="handleProcessSubmit">确定</el-button>
      </template>
    </el-dialog>

    <!-- 采购计划预览对话框 -->
    <el-dialog v-model="purchasePreviewVisible" title="申请采购计划" width="550px">
      <el-descriptions :column="2" border v-if="purchasePreview">
        <el-descriptions-item label="物料编码">{{ purchasePreview.material_code }}</el-descriptions-item>
        <el-descriptions-item label="物料名称">{{ purchasePreview.material_name }}</el-descriptions-item>
        <el-descriptions-item label="规格型号" span="2">{{ purchasePreview.material_spec || '-' }}</el-descriptions-item>
        <el-descriptions-item label="单位">{{ purchasePreview.material_unit }}</el-descriptions-item>
        <el-descriptions-item label="仓库">{{ purchasePreview.warehouse_name || '-' }}</el-descriptions-item>
        <el-descriptions-item label="当前库存">{{ purchasePreview.current_quantity }}</el-descriptions-item>
        <el-descriptions-item label="应急阈值">{{ purchasePreview.threshold_min || '-' }}</el-descriptions-item>
        <el-descriptions-item label="来源" span="2">{{ purchasePreview.source_label }}</el-descriptions-item>
      </el-descriptions>
      <el-form label-width="100px" style="margin-top: 16px">
        <el-form-item label="采购数量">
          <el-input-number v-model="purchasePreview.quantity" :min="1" :precision="0" style="width: 200px" />
          <span style="margin-left: 8px; color: #909399; font-size: 12px;">
            建议至少 {{ purchasePreview?.suggested_qty ?? 1 }}
          </span>
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="purchasePreview.remark" type="textarea" :rows="2" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="purchasePreviewVisible = false">取消</el-button>
        <el-button type="primary" @click="handleConfirmPurchase">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, reactive, computed, onMounted, onBeforeUnmount } from 'vue'
import { ElMessage } from 'element-plus'
import { materialAPI, outboundAPI } from '@/api/services'
import TableScrollWrapper from '@/components/TableScrollWrapper.vue'

export default {
  name: 'EmergencyMaterial',
  components: { TableScrollWrapper },
  setup() {
    const tab = ref('stock')
    const loading = ref(false)
    const loadingRecords = ref(false)
    const emergencyList = ref([])
    const recordList = ref([])

    // 处理对话框
    const processVisible = ref(false)
    const currentItem = ref({})
    const processForm = reactive({ method: 'purchase', remark: '' })

    // 采购预览对话框
    const purchasePreviewVisible = ref(false)
    const purchasePreview = ref(null)

    const lowStockCount = computed(() => emergencyList.value.filter(m => belowThreshold(m)).length)

    const belowThreshold = (row) => {
      const stock = row.stock_quantity ?? 0
      const threshold = row.emergency_threshold ?? 0
      return threshold > 0 && stock < threshold
    }

    const calcPurchaseQty = (currentQty, thresholdMin) => {
      const gap = (thresholdMin || 0) - (currentQty || 0)
      if (gap <= 0) return thresholdMin || 1
      return Math.max(thresholdMin, gap * 2)
    }

    const rowClassName = ({ row }) => belowThreshold(row) ? 'emergency-row-low' : ''

    const loadData = async () => {
      loading.value = true
      try {
        const res = await materialAPI.emergency()
        emergencyList.value = res.data.list || []
      } catch (e) {
        ElMessage.error('加载应急物资失败')
      } finally {
        loading.value = false
      }
    }

    const loadRecords = async () => {
      loadingRecords.value = true
      try {
        const res = await outboundAPI.list({ page_size: 200 })
        const all = res.data.list || []
        const emergencyCodes = new Set(emergencyList.value.map(m => m.code))
        recordList.value = all.filter(o => emergencyCodes.has(o.material_code))
      } catch (e) {
        recordList.value = []
      } finally {
        loadingRecords.value = false
      }
    }

    const onTabChange = (name) => {
      if (name === 'records' && !recordList.value.length) loadRecords()
    }

    // ---- 处理逻辑 ----

    const handleProcess = (row) => {
      if (!row.warehouse_id) {
        ElMessage.warning('该物料无库存数据，无法确定仓库，请先入库后再处理')
        return
      }
      currentItem.value = row
      Object.assign(processForm, { method: 'purchase', remark: '' })
      processVisible.value = true
    }

    const handleProcessSubmit = async () => {
      try {
        const item = currentItem.value

        if (processForm.method === 'purchase') {
          processVisible.value = false
          purchasePreview.value = {
            material_id: item.id,
            material_code: item.code,
            material_name: item.name,
            material_spec: item.specification || '',
            material_unit: item.unit || '',
            warehouse_id: item.warehouse_id,
            warehouse_name: item.warehouse_name || '',
            current_quantity: item.stock_quantity ?? 0,
            threshold_min: item.emergency_threshold ?? 0,
            suggested_qty: calcPurchaseQty(item.stock_quantity ?? 0, item.emergency_threshold ?? 0),
            source_label: '应急物资-生成采购计划',
            remark: `应急物资自动生成: ${item.name}`,
          }
          purchasePreview.value.quantity = purchasePreview.value.suggested_qty || 1
          purchasePreviewVisible.value = true
        } else {
          // 忽略/手动处理：关闭对话框，刷新数据
          const methodLabel = { ignore: '已忽略', manual: '手动处理' }
          ElMessage.success(`应急物资已标记为: ${methodLabel[processForm.method]}`)
          processVisible.value = false
          loadData()
        }
      } catch (error) {
        ElMessage.error(error.response?.data?.detail || error.message || '处理失败')
      }
    }

    const handleConfirmPurchase = async () => {
      try {
        const p = purchasePreview.value
        const { purchaseAPI } = await import('@/api/services')
        const res = await purchaseAPI.create({
          material_id: p.material_id,
          warehouse_id: p.warehouse_id,
          quantity: p.quantity,
          remark: p.remark || `应急物资自动生成: ${p.material_name}`,
        })
        purchasePreviewVisible.value = false
        ElMessage.success(`采购单 ${res.data.purchase_no} 已推送至审批中心`)
        loadData()
      } catch (error) {
        ElMessage.error(error.response?.data?.detail || error.message || '创建采购单失败')
      }
    }

    // ---- 表格高度 ----

    const tableMaxHeight = ref(600)
    const calcTableHeight = () => {
      tableMaxHeight.value = window.innerHeight - 240
    }

    onMounted(() => {
      calcTableHeight();
      window.addEventListener('resize', calcTableHeight);
      loadData();
    })

    onBeforeUnmount(() => {
      window.removeEventListener('resize', calcTableHeight);
    })

    return {
      tab, loading, loadingRecords, emergencyList, recordList, tableMaxHeight,
      lowStockCount, belowThreshold, rowClassName, loadData, onTabChange,
      processVisible, processForm, handleProcess, handleProcessSubmit,
      purchasePreviewVisible, purchasePreview, handleConfirmPurchase,
    }
  }
}
</script>

<style scoped>
.card-header { display: flex; justify-content: space-between; align-items: center; }
.stat-row { margin-bottom: 20px; }
:deep(.emergency-row-low) { background-color: #fef0f0 !important; }
</style>
