<template>
  <div class="inventory-ledger">
    <!-- 统计卡片 -->
    <el-row :gutter="16" class="stat-cards">
      <el-col :span="6">
        <el-card shadow="never" class="stat-card">
          <div class="stat-value">{{ formatNum(pagination.total) }}</div>
          <div class="stat-label">总记录数</div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="never" class="stat-card stat-in">
          <div class="stat-value text-success">+{{ formatNum(stats.totalIn) }}</div>
          <div class="stat-label">入库总量</div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="never" class="stat-card stat-out">
          <div class="stat-value text-danger">-{{ formatNum(stats.totalOut) }}</div>
          <div class="stat-label">出库总量</div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="never" class="stat-card stat-balance">
          <div class="stat-value">{{ formatNum(stats.totalMaterials) }}</div>
          <div class="stat-label">涉及物料种类</div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 主卡片 -->
    <el-card shadow="never" class="main-card">
      <!-- 搜索区域 -->
      <div class="search-area">
        <el-form :inline="true" :model="searchForm" class="search-form">
          <el-form-item label="物料编码">
            <el-input v-model="searchForm.material_code" placeholder="请输入" clearable style="width:140px" />
          </el-form-item>
          <el-form-item label="物料名称">
            <el-input v-model="searchForm.material_name" placeholder="请输入" clearable style="width:150px" />
          </el-form-item>
          <el-form-item label="关联单号">
            <el-input v-model="searchForm.business_no" placeholder="入库单/出库单号" clearable style="width:160px" />
          </el-form-item>
          <el-form-item label="业务类型">
            <el-select v-model="searchForm.business_type" placeholder="全部" clearable style="width:120px">
              <el-option label="入库" value="inbound" />
              <el-option label="出库" value="outbound" />
              <el-option label="调入" value="transfer_in" />
              <el-option label="调出" value="transfer_out" />
              <el-option label="调整" value="adjust" />
              <el-option label="盘点" value="check" />
            </el-select>
          </el-form-item>
          <el-form-item label="日期范围" class="date-range-item">
            <el-date-picker
              v-model="searchForm.date_range"
              type="daterange"
              range-separator="至"
              start-placeholder="开始日期"
              end-placeholder="结束日期"
              value-format="YYYY-MM-DD"
              style="width:240px"
              unlink-panels
            />
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="handleSearch">
              <el-icon><Search /></el-icon>
              搜索
            </el-button>
            <el-button @click="handleReset">重置</el-button>
          </el-form-item>
        </el-form>
      </div>

      <!-- 表格操作栏 -->
      <div class="table-toolbar">
        <div class="table-title">
          <el-icon><List /></el-icon>
          <span>流水明细</span>
        </div>
        <el-button @click="handleExport">
          <el-icon><Download /></el-icon>
          导出
        </el-button>
      </div>

      <!-- 表格 -->
      <el-table
        :data="tableData"
        v-loading="loading"
        border
        stripe
        style="width:100%"
        :header-cell-style="{ background: '#f5f7fa', color: '#303133', fontWeight: 600 }"
        @row-click="handleRowClick"
      >
        <el-table-column type="index" label="序号" width="56" align="center" />
        <el-table-column prop="material_code" label="物料编码" width="120" show-overflow-tooltip sortable />
        <el-table-column prop="material_name" label="物料名称" min-width="140" show-overflow-tooltip sortable />
        <el-table-column prop="warehouse_name" label="仓库" width="110" show-overflow-tooltip sortable />
        <el-table-column prop="business_type" label="业务类型" width="120" align="center" sortable :filters="[
          {text:'采购入库',value:'inbound'},{text:'销售出库',value:'outbound'},
          {text:'调拨入库',value:'transfer_in'},{text:'调拨出库',value:'transfer_out'},
          {text:'库存调整',value:'adjustment'},{text:'盘盈入库',value:'inventory_gain'},{text:'盘亏出库',value:'inventory_loss'},
          {text:'退货入库',value:'return_in'},{text:'退货出库',value:'return_out'},{text:'越库领用',value:'cross_docking'}
        ]" filter-placement="bottom">
          <template #default="{ row }">
            <el-tag :type="getTypeTag(row.business_type)" size="small" effect="plain" round>
              {{ getTypeName(row.business_type) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="quantity_change" label="数量变化" width="110" align="center" sortable>
          <template #default="{ row }">
            <span :class="['change-badge', row.quantity_change > 0 ? 'change-in' : (row.quantity_change < 0 ? 'change-out' : 'change-zero')]">
              <el-icon v-if="row.quantity_change > 0" class="change-icon"><Top /></el-icon>
              <el-icon v-else-if="row.quantity_change < 0" class="change-icon"><Bottom /></el-icon>
              {{ row.quantity_change > 0 ? '+' : '' }}{{ formatNum(row.quantity_change) }}
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="quantity_before" label="变化前" width="90" align="right" sortable>
          <template #default="{ row }">
            {{ formatNum(row.quantity_before) }}
          </template>
        </el-table-column>
        <el-table-column prop="quantity_after" label="变化后" width="90" align="right" sortable>
          <template #default="{ row }">
            <span class="qty-after">{{ formatNum(row.quantity_after) }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="order_no" label="关联单号" width="150" show-overflow-tooltip sortable />
        <el-table-column prop="operator_name" label="操作人" width="80" align="center" sortable />
        <el-table-column prop="create_time" label="操作时间" width="165" sortable>
          <template #default="{ row }">
            <span class="time-text">{{ row.create_time }}</span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="80" fixed="right" align="center">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click.stop="handleTrace(row)">
              追溯
            </el-button>
          </template>
        </el-table-column>

        <!-- 空状态 -->
        <template #empty>
          <el-empty description="暂无台账记录" :image-size="80" />
        </template>
      </el-table>

      <!-- 分页 -->
      <div class="pagination-wrapper">
        <el-pagination
          :current-page="pagination.page"
          :page-size="pagination.pageSize"
          :total="pagination.total"
          :page-sizes="[10, 20, 50, 100]"
          layout="total, sizes, prev, pager, next, jumper"
          background
          @current-change="(val) => { pagination.page = val; loadData() }"
          @size-change="(val) => { pagination.pageSize = val; loadData() }"
        />
      </div>
    </el-card>

    <!-- 追溯对话框 -->
    <el-dialog v-model="traceVisible" title="物料追溯" width="820px" top="5vh" :close-on-click-modal="false">
      <div class="trace-header">
        <el-descriptions :column="4" border size="small">
          <el-descriptions-item label="物料编码" align="center">{{ traceData.material_code }}</el-descriptions-item>
          <el-descriptions-item label="物料名称" align="center">{{ traceData.material_name }}</el-descriptions-item>
          <el-descriptions-item label="规格型号" align="center">{{ traceData.specification || '-' }}</el-descriptions-item>
          <el-descriptions-item label="单位" align="center">{{ traceData.unit || '-' }}</el-descriptions-item>
        </el-descriptions>
      </div>
      <div class="trace-body">
        <div class="trace-timeline" v-if="traceList.length > 0">
          <div v-for="(item, idx) in traceList" :key="idx" class="trace-item" :class="getTraceClass(item)">
            <div class="trace-dot" :class="getTraceDotClass(item)"></div>
            <div class="trace-line" v-if="idx < traceList.length - 1"></div>
            <div class="trace-content">
              <div class="trace-top">
                <el-tag :type="getTypeTag(item.business_type)" size="small" effect="plain" round>
                  {{ getTypeName(item.business_type) }}
                </el-tag>
                <span class="trace-order-no">{{ item.order_no }}</span>
              </div>
              <div class="trace-detail">
                <span :class="item.quantity_change > 0 ? 'text-success' : 'text-danger'" class="trace-qty">
                  {{ item.quantity_change > 0 ? '+' : '' }}{{ formatNum(item.quantity_change) }}
                </span>
                <span class="trace-after">结存: {{ formatNum(item.quantity_after) }}</span>
                <span class="trace-operator">{{ item.operator_name || '-' }}</span>
                <span class="trace-time">{{ item.create_time }}</span>
              </div>
              <div class="trace-remark" v-if="item.remark">
                <el-icon><ChatDotSquare /></el-icon>
                {{ item.remark }}
              </div>
            </div>
          </div>
        </div>
        <el-empty v-else description="暂无追溯数据" :image-size="60" />
      </div>
      <template #footer>
        <el-button @click="traceVisible = false">关闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { List, Download, Top, Bottom, ChatDotSquare, Search } from '@element-plus/icons-vue'
import { inventoryLedgerAPI } from '@/api/services'

export default {
  name: 'InventoryLedger',
  components: { Search, List, Download, Top, Bottom, ChatDotSquare },
  setup() {
    const loading = ref(false)
    const traceVisible = ref(false)
    const tableData = ref([])
    const traceList = ref([])
    const traceData = ref({})
    const stats = reactive({ totalIn: 0, totalOut: 0, totalMaterials: 0 })

    const searchForm = reactive({ keyword: '', business_no: '', business_type: '', date_range: [] })
    const pagination = reactive({ page: 1, pageSize: 20, total: 0 })

    const formatNum = (val) => {
      if (val === null || val === undefined || val === '') return '0'
      const num = Number(val)
      if (isNaN(num)) return val
      return num.toLocaleString('zh-CN')
    }

    const getTypeTag = (type) => {
      const map = {
        inbound: 'success', outbound: 'warning',
        transfer_in: 'primary', transfer_out: 'info',
        adjustment: '', inventory_gain: 'success', inventory_loss: 'danger',
        return_in: 'warning', return_out: 'warning',
        cross_docking: 'primary', initial: 'info'
      }
      return map[type] || 'info'
    }

    const getTypeName = (type) => {
      const map = {
        inbound: '采购入库', outbound: '销售出库',
        transfer_in: '调拨入库', transfer_out: '调拨出库',
        adjustment: '库存调整',
        inventory_gain: '盘盈入库', inventory_loss: '盘亏出库',
        return_in: '退货入库', return_out: '退货出库',
        cross_docking: '越库领用', initial: '期初录入'
      }
      return map[type] || type
    }

    const getTraceClass = (item) => {
      return item.quantity_change > 0 ? 'trace-in' : (item.quantity_change < 0 ? 'trace-out' : '')
    }

    const getTraceDotClass = (item) => {
      return item.quantity_change > 0 ? 'dot-in' : (item.quantity_change < 0 ? 'dot-out' : 'dot-zero')
    }

    const loadData = async () => {
      loading.value = true
      try {
        const params = {
          skip: (pagination.page - 1) * pagination.pageSize,
          limit: pagination.pageSize
        }
        if (searchForm.keyword) params.keyword = searchForm.keyword
        if (searchForm.business_no) params.related_doc_no = searchForm.business_no
        if (searchForm.business_type) params.ledger_type = searchForm.business_type
        if (searchForm.date_range?.[0]) params.start_date = searchForm.date_range[0]
        if (searchForm.date_range?.[1]) params.end_date = searchForm.date_range[1]

        const res = await inventoryLedgerAPI.getLedgerList(params)
        const data = res.data || {}
        const rawList = data.list || []
        // 映射后端字段名为前端模板所用
        tableData.value = rawList.map(item => ({
          ...item,
          quantity_change: item.change_quantity,
          quantity_before: item.before_quantity,
          quantity_after: item.after_quantity,
          order_no: item.business_no,
          create_time: item.created_at,
          specification: item.material_spec,
          unit: item.material_unit,
        }))
        pagination.total = data.total || 0

        // 统计
        stats.totalIn = rawList.filter(r => r.change_quantity > 0).reduce((s, r) => s + Math.abs(Number(r.change_quantity || 0)), 0)
        stats.totalOut = rawList.filter(r => r.change_quantity < 0).reduce((s, r) => s + Math.abs(Number(r.change_quantity || 0)), 0)
        stats.totalMaterials = new Set(rawList.map(r => r.material_code).filter(Boolean)).size
      } catch (error) {
        console.error(error)
      } finally {
        loading.value = false
      }
    }

    const handleSearch = () => {
      pagination.page = 1
      loadData()
    }

    const handleReset = () => {
      Object.assign(searchForm, { keyword: '', business_no: '', business_type: '', date_range: [] })
      pagination.page = 1
      loadData()
    }

    const handleTrace = async (row) => {
      try {
        const res = await inventoryLedgerAPI.getMaterialTrace(row.material_id)
        traceData.value = {
          material_code: row.material_code,
          material_name: row.material_name,
          specification: row.material_spec || row.specification,
          unit: row.material_unit || row.unit
        }
        // 映射后端字段名为前端模板所用
        const rawList = res.data.list || []
        traceList.value = rawList.map(item => ({
          ...item,
          order_no: item.business_no,
          quantity_change: item.change_quantity,
          quantity_after: item.after_quantity,
          create_time: item.created_at
        }))
        traceVisible.value = true
      } catch (error) {
        ElMessage.error(error.response?.data?.detail || error.message || '追溯查询失败')
      }
    }

    const handleRowClick = () => {
      // 可选: 点击行展开详情, 预留
    }

    const handleExport = async () => {
      try {
        const payload = {
          keyword: searchForm.keyword || undefined,
          ledger_type: searchForm.business_type || undefined,
          start_date: searchForm.date_range?.[0] || undefined,
          end_date: searchForm.date_range?.[1] || undefined,
          export_format: 'excel'
        }
        const res = await inventoryLedgerAPI.exportLedger(payload)
        // 后端返回的是 JSON 数据列表，前端转 CSV 下载
        const data = res.data?.data || res.data || []
        if (!data.length) {
          ElMessage.warning('没有可导出的数据')
          return
        }
        // 生成 CSV
        const headers = Object.keys(data[0])
        const csvRows = [headers.join(',')]
        for (const row of data) {
          csvRows.push(headers.map(h => {
            const val = row[h]
            return val !== null && val !== undefined ? `"${String(val).replace(/"/g, '""')}"` : ''
          }).join(','))
        }
        const bom = '﻿'
        const csvContent = bom + csvRows.join('\n')
        const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' })
        const url = window.URL.createObjectURL(blob)
        const link = document.createElement('a')
        link.href = url
        link.download = `库存台账_${new Date().toISOString().slice(0, 10)}.csv`
        link.click()
        window.URL.revokeObjectURL(url)
        ElMessage.success('导出成功')
      } catch (error) {
        ElMessage.error(error.response?.data?.detail || error.message || '导出失败')
      }
    }

    onMounted(() => { loadData() })

    return {
      loading, traceVisible, tableData, traceList, traceData, stats,
      searchForm, pagination, formatNum,
      getTypeTag, getTypeName, getTraceClass, getTraceDotClass,
      loadData, handleSearch, handleReset, handleTrace, handleRowClick, handleExport
    }
  }
}
</script>

<style scoped>
.inventory-ledger {
  padding: 16px;
  background: #f0f2f5;
  min-height: calc(100vh - 60px);
}

/* 统计卡片 */
.stat-cards {
  margin-bottom: 16px;
}
.stat-card {
  border-radius: 8px;
  border-left: 4px solid #409eff;
  transition: transform 0.2s;
}
.stat-card:hover {
  transform: translateY(-2px);
}
.stat-card.stat-in { border-left-color: #67c23a; }
.stat-card.stat-out { border-left-color: #e6a23c; }
.stat-card.stat-balance { border-left-color: #909399; }
.stat-value {
  font-size: 28px;
  font-weight: 700;
  line-height: 1.2;
  color: #303133;
}
.stat-label {
  font-size: 13px;
  color: #909399;
  margin-top: 4px;
}

/* 主卡片 */
.main-card {
  border-radius: 8px;
}
.main-card :deep(.el-card__body) {
  padding: 20px;
}

/* 搜索区域 */
.search-area {
  margin-bottom: 16px;
  padding-bottom: 16px;
  border-bottom: 1px solid #ebeef5;
}
.search-form {
  display: flex;
  flex-wrap: wrap;
  align-items: flex-end;
  gap: 12px 16px;
}
.search-item {
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.search-label {
  font-size: 13px;
  color: #606266;
  font-weight: 500;
}
.search-actions {
  flex-direction: row;
  align-items: flex-end;
  gap: 8px;
}

/* 表格操作栏 */
.table-toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}
.table-title {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 15px;
  font-weight: 600;
  color: #303133;
}

/* 表格 */
.el-table {
  border-radius: 6px;
}
.el-table :deep(th.el-table__cell) {
  background-color: #f5f7fa !important;
}
.el-table :deep(.el-table__row:hover) {
  cursor: pointer;
}

/* 数量变化徽标 */
.change-badge {
  display: inline-flex;
  align-items: center;
  gap: 2px;
  padding: 2px 10px;
  border-radius: 10px;
  font-weight: 700;
  font-size: 13px;
  min-width: 50px;
  justify-content: center;
}
.change-icon {
  font-size: 12px;
}
.change-in {
  color: #67c23a;
  background: #f0f9eb;
}
.change-out {
  color: #f56c6c;
  background: #fef0f0;
}
.change-zero {
  color: #909399;
  background: #f5f7fa;
}

.qty-after {
  font-weight: 600;
  color: #303133;
}
.time-text {
  font-size: 12px;
  color: #606266;
}

/* 分页 */
.pagination-wrapper {
  display: flex;
  justify-content: flex-end;
  margin-top: 16px;
  padding-top: 16px;
  border-top: 1px solid #ebeef5;
}

/* 追溯对话框 */
.trace-header {
  margin-bottom: 20px;
}
.trace-body {
  max-height: 460px;
  overflow-y: auto;
  padding: 0 4px;
}
/* 时间线 */
.trace-timeline {
  position: relative;
  padding-left: 20px;
}
.trace-item {
  position: relative;
  padding-bottom: 20px;
}
.trace-item:last-child {
  padding-bottom: 0;
}
.trace-dot {
  position: absolute;
  left: -20px;
  top: 4px;
  width: 12px;
  height: 12px;
  border-radius: 50%;
  z-index: 1;
  border: 2px solid #c0c4cc;
  background: #fff;
}
.dot-in { border-color: #67c23a; background: #e1f3d8; }
.dot-out { border-color: #e6a23c; background: #faecd8; }
.dot-zero { border-color: #c0c4cc; background: #f5f7fa; }
.trace-line {
  position: absolute;
  left: -15px;
  top: 16px;
  width: 2px;
  bottom: 0;
  background: #ebeef5;
}
.trace-content {
  background: #fafafa;
  border-radius: 6px;
  padding: 10px 14px;
  border: 1px solid #f0f0f0;
  transition: background 0.2s;
}
.trace-content:hover {
  background: #f5f7fa;
}
.trace-top {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 6px;
}
.trace-order-no {
  font-size: 12px;
  color: #909399;
  font-family: monospace;
}
.trace-detail {
  display: flex;
  align-items: center;
  gap: 14px;
  font-size: 13px;
  flex-wrap: wrap;
}
.trace-qty {
  font-weight: 700;
  font-size: 15px;
}
.trace-after, .trace-operator, .trace-time {
  color: #606266;
}
.trace-remark {
  margin-top: 6px;
  font-size: 12px;
  color: #909399;
  display: flex;
  align-items: center;
  gap: 4px;
}

.text-success { color: #67c23a; font-weight: 600; }
.text-danger { color: #f56c6c; font-weight: 600; }
</style>
