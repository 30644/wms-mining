<template>
  <div class="material-distribution">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>物料位置分布</span>
          <div class="header-right">
            <el-select v-model="selectedWarehouse" placeholder="全部仓库" clearable style="width: 200px" @change="loadData">
              <el-option v-for="w in warehouseOptions" :key="w.id" :label="w.name" :value="w.id" />
            </el-select>
            <el-button type="primary" @click="loadData">刷新</el-button>
            <el-button type="warning" @click="handleReorganize" :loading="reorgLoading">整理库位</el-button>
          </div>
        </div>
      </template>

      <!-- 汇总统计 -->
      <el-row :gutter="16" class="stat-row">
        <el-col :span="6">
          <el-card shadow="never" class="stat-card">
            <div class="stat-value">{{ summary.warehouse_count }}</div>
            <div class="stat-label">仓库总数</div>
          </el-card>
        </el-col>
        <el-col :span="6">
          <el-card shadow="never" class="stat-card">
            <div class="stat-value">{{ summary.total_materials }}</div>
            <div class="stat-label">物料种类</div>
          </el-card>
        </el-col>
        <el-col :span="6">
          <el-card shadow="never" class="stat-card">
            <div class="stat-value">{{ formatVolume(summary.total_capacity) }}</div>
            <div class="stat-label">总容量 (m³)</div>
          </el-card>
        </el-col>
        <el-col :span="6">
          <el-card shadow="never" class="stat-card">
            <div class="stat-value">{{ summary.usage_rate }}%</div>
            <div class="stat-label">总体使用率</div>
          </el-card>
        </el-col>
      </el-row>

      <!-- 图表区域 -->
      <el-row :gutter="16" class="chart-row">
        <el-col :span="14">
          <el-card shadow="never">
            <template #header><span>仓库容量对比</span></template>
            <div ref="capacityChart" style="height: 320px"></div>
          </el-card>
        </el-col>
        <el-col :span="10">
          <el-card shadow="never">
            <template #header><span>物料分类分布</span></template>
            <div ref="categoryChart" style="height: 320px"></div>
          </el-card>
        </el-col>
      </el-row>

      <!-- 仓库详情 -->
      <div v-for="wh in warehouses" :key="wh.id" style="margin-top: 20px">
        <el-card shadow="never">
          <template #header>
            <div class="wh-header">
              <div>
                <strong>{{ wh.name }}</strong>
                <el-tag size="small" style="margin-left: 8px">{{ wh.code }}</el-tag>
                <span class="wh-meta">{{ wh.location_count }} 库位 / {{ wh.shelf_count }} 货架 / {{ wh.material_count }} 物料 / {{ wh.category_count }} 分类</span>
              </div>
              <div class="wh-usage">
                <span>使用率：</span>
                <el-progress :percentage="wh.usage_rate" :status="wh.usage_rate >= 90 ? 'exception' : wh.usage_rate >= 60 ? 'warning' : 'success'" :stroke-width="14" style="width: 180px; display: inline-block" />
              </div>
            </div>
          </template>

          <!-- 货架图片：每个货架以可视化框架显示各层物料和容量 -->
          <div v-if="wh.shelves.length" class="shelf-visual-container">
            <div v-for="shelf in wh.shelves" :key="shelf.shelf_id" class="shelf-frame">
              <div class="shelf-top">{{ shelf.shelf_code }}
                <span class="shelf-frame-meta">{{ shelf.location_count }}库位 {{ shelf.material_count }}物料</span>
                <span class="shelf-frame-rate" :class="usageColorClass(shelf.usage_rate)">{{ shelf.usage_rate }}%</span>
              </div>
              <div class="shelf-body">
                <div v-for="lv in shelf.levels" :key="lv.level" class="shelf-level"
                  :style="{ height: calcLevelHeight(lv, shelf.levels) }">
                  <div class="lv-left">
                    <span class="lv-num">{{ 'L' + lv.level }}</span>
                    <div class="lv-bar-col">
                      <div class="lv-bar-track">
                        <div class="lv-bar-fill" :class="usageColorClass(lv.usage_rate)"
                          :style="{ width: Math.min(lv.usage_rate, 100) + '%' }"></div>
                      </div>
                      <div class="lv-space-text">
                        <span>{{ formatVolume(lv.used_space) }} / {{ formatVolume(lv.capacity) }} m³</span>
                        <span :class="usageColorClass(lv.usage_rate)" style="margin-left:8px">
                          剩余 {{ formatVolume(lv.available_space) }} m³
                        </span>
                      </div>
                    </div>
                  </div>
                  <div class="lv-right">
                    <div class="lv-materials">
                      <template v-if="getLevelMats(shelf.shelf_id, lv.level, wh.locations).length">
                        <el-tooltip v-for="m in getLevelMats(shelf.shelf_id, lv.level, wh.locations).slice(0, 4)"
                          :key="m.material_id"
                          :content="m.material_name + ' × ' + m.total_qty + ' ' + m.unit + ' / ' + formatVolume(m.total_space) + ' m³'"
                          placement="top">
                          <span class="mat-pill" :style="{ background: catColor(m.category_name) }">
                            {{ m.material_name }}
                          </span>
                        </el-tooltip>
                        <span v-if="getLevelMats(shelf.shelf_id, lv.level, wh.locations).length > 4"
                          class="mat-pill mat-more">+{{ getLevelMats(shelf.shelf_id, lv.level, wh.locations).length - 4 }}</span>
                      </template>
                      <span v-else class="lv-empty">空</span>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- 库位明细表格 -->
          <el-table :data="wh.locations" border stripe size="small" row-key="location_id" @expand-change="(row, expanded) => handleLocExpand(row, expanded, wh)">
            <el-table-column type="index" label="序号" width="50" />
            <el-table-column prop="location_code" label="库位编码" width="120" sortable />
            <el-table-column label="容量" width="200">
              <template #default="{ row }">
                <el-progress
                  :percentage="Math.min(row.usage_rate, 100)"
                  :status="row.usage_rate >= 90 ? 'exception' : row.usage_rate >= 60 ? 'warning' : 'success'"
                  :stroke-width="16"
                  :format="() => `${formatVolume(row.used_space)} / ${formatVolume(row.capacity)} ${row.capacity_unit}`"
                />
              </template>
            </el-table-column>
            <el-table-column label="使用率" width="80" sortable prop="usage_rate">
              <template #default="{ row }">{{ row.usage_rate }}%</template>
            </el-table-column>
            <el-table-column label="物料种数" width="80" sortable prop="material_count" />
            <el-table-column label="物料" min-width="200">
              <template #default="{ row }">
                <el-tag v-for="m in (row.materials || []).slice(0, 3)" :key="m.material_id" size="small" style="margin-right: 4px; margin-bottom: 2px">{{ m.material_name }}</el-tag>
                <el-tag v-if="(row.materials || []).length > 3" size="small" type="info">+{{ row.materials.length - 3 }}</el-tag>
                <span v-if="!row.materials.length" class="empty-tip">空库位</span>
              </template>
            </el-table-column>
            <el-table-column label="分类" width="120">
              <template #default="{ row }">
                <el-tag v-if="(row.materials || []).length" size="small" type="success">{{ row.materials[0]?.category_name || '-' }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column type="expand" width="40">
              <template #default="{ row }">
                <div v-if="row._expanded">
                  <el-table :data="row.materials" size="small" border>
                    <el-table-column prop="material_code" label="物料编码" width="110" />
                    <el-table-column prop="material_name" label="物料名称" min-width="160" />
                    <el-table-column prop="category_name" label="分类" width="100" />
                    <el-table-column prop="quantity" label="数量" width="80" />
                    <el-table-column prop="unit" label="单位" width="60" />
                    <el-table-column label="单件体积" width="100">
                      <template #default="{ row }">{{ row.unit_volume }} {{ row.volume_unit }}</template>
                    </el-table-column>
                    <el-table-column label="占用空间" width="110">
                      <template #default="{ row }">{{ formatVolume(row.space_used) }} {{ row.volume_unit }}</template>
                    </el-table-column>
                  </el-table>
                  <div v-if="!row.materials.length" class="empty-tip" style="padding: 12px; text-align: center">该库位暂无库存</div>
                </div>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </div>
    </el-card>
  </div>
</template>

<script>
import { nextTick, onBeforeUnmount, onMounted, onUnmounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from "element-plus"
import * as echarts from "echarts"
import { warehouseAPI } from "@/api/services"

export default {
  name: "MaterialDistribution",
  setup() {
    const selectedWarehouse = ref(null)
    const warehouseOptions = ref([])
    const warehouses = ref([])
    const summary = reactive({
      warehouse_count: 0, total_materials: 0,
      total_capacity: 0, total_used_space: 0, available_space: 0, usage_rate: 0,
    })
    const capacityChart = ref(null)
    const categoryChart = ref(null)
    let capacityChartInstance = null
    let categoryChartInstance = null
    const reorgLoading = ref(false)

    const formatVolume = (v) => {
      const n = Number(v) || 0
      return n >= 1000 ? n.toFixed(1) : n.toFixed(2)
    }

    const loadData = async () => {
      try {
        const res = await warehouseAPI.getMaterialDistribution({
          warehouse_id: selectedWarehouse.value || undefined,
        })
        const data = res.data || {}
        warehouses.value = data.warehouses || []
        Object.assign(summary, data.summary || {})

        // 提取仓库选项
        if (!selectedWarehouse.value) {
          warehouseOptions.value = (data.warehouses || []).map((w) => ({
            id: w.id, name: w.name,
          }))
        }

        await nextTick()
        renderCharts()
      } catch (e) {
        ElMessage.error("加载物料分布数据失败")
        console.error(e)
      }
    }

    const renderCharts = () => {
      // 仓库容量柱状图
      if (capacityChart.value) {
        if (capacityChartInstance) capacityChartInstance.dispose()
        capacityChartInstance = echarts.init(capacityChart.value)
        const wh = warehouses.value
        capacityChartInstance.setOption({
          tooltip: {
            trigger: "axis",
            formatter: (params) => {
              let s = `<strong>${params[0].name}</strong><br/>`
              params.forEach((p) => {
                s += `${p.marker} ${p.seriesName}: ${formatVolume(p.value)} m³<br/>`
              })
              return s
            },
          },
          legend: { data: ["总容量", "已使用", "可用"], bottom: 0 },
          grid: { left: 60, right: 20, top: 20, bottom: 40 },
          xAxis: {
            type: "category",
            data: wh.map((w) => w.name),
            axisLabel: { rotate: wh.length > 4 ? 20 : 0 },
          },
          yAxis: { type: "value", name: "m³" },
          series: [
            {
              name: "总容量",
              type: "bar",
              stack: "capacity",
              data: wh.map((w) => w.total_capacity),
              itemStyle: { color: "#E4E7ED" },
            },
            {
              name: "已使用",
              type: "bar",
              stack: "capacity",
              data: wh.map((w) => w.total_used_space),
              itemStyle: {
                color: (p) => {
                  const rate = wh[p.dataIndex]?.usage_rate || 0
                  return rate >= 90 ? "#F56C6C" : rate >= 60 ? "#E6A23C" : "#67C23A"
                },
              },
            },
            {
              name: "可用",
              type: "bar",
              stack: "capacity",
              data: wh.map((w) => Math.max(0, w.total_capacity - w.total_used_space)),
              itemStyle: { color: "#409EFF" },
              label: {
                show: true,
                position: "top",
                formatter: (p) => `${wh[p.dataIndex]?.usage_rate || 0}%`,
                fontSize: 11,
              },
            },
          ],
        })
      }

      // 分类饼图
      if (categoryChart.value) {
        if (categoryChartInstance) categoryChartInstance.dispose()
        categoryChartInstance = echarts.init(categoryChart.value)
        const catMap = new Map()
        warehouses.value.forEach((wh) => {
          (wh.category_distribution || []).forEach((cd) => {
            if (catMap.has(cd.category_name)) {
              catMap.get(cd.category_name).total_quantity += cd.total_quantity
            } else {
              catMap.set(cd.category_name, { ...cd })
            }
          })
        })
        const catData = Array.from(catMap.values())
          .sort((a, b) => b.total_quantity - a.total_quantity)
          .slice(0, 10)
        const colors = ["#409EFF", "#67C23A", "#E6A23C", "#F56C6C", "#909399",
          "#B37FEB", "#36CFC9", "#F2A8B8", "#79BBFF", "#B3E19B"]

        categoryChartInstance.setOption({
          tooltip: {
            formatter: (p) => {
              const d = p.data
              return `<strong>${d.name}</strong><br/>数量: ${d.value}<br/>占比: ${p.percent}%`
            },
          },
          legend: { type: "scroll", bottom: 0, orient: "horizontal" },
          series: [
            {
              type: "pie",
              radius: ["30%", "55%"],
              center: ["50%", "45%"],
              data: catData.map((d, i) => ({
                name: d.category_name,
                value: d.total_quantity,
                itemStyle: { color: colors[i % colors.length] },
              })),
              label: { show: false },
              emphasis: {
                label: { show: true, fontSize: 13, fontWeight: "bold" },
              },
            },
          ],
        })
      }

    }

    const handleLocExpand = (row, expanded) => {
      row._expanded = expanded
    }

    const handleReorganize = async () => {
      try {
        await ElMessageBox.confirm(
          "将把所有库存按物料分类整理到同一货架的相邻库位，\n相同物料尽量合并到同一库位。\n确定继续？",
          "整理库位",
          { type: "warning", confirmButtonText: "确定整理", cancelButtonText: "取消" }
        )
      } catch {
        return
      }
      reorgLoading.value = true
      try {
        const res = await warehouseAPI.reorganizeByCategory({
          warehouse_id: selectedWarehouse.value || undefined,
        })
        ElMessage.success(res.message || "整理完成")
        loadData()
      } catch (e) {
        ElMessage.error("整理失败: " + (e.message || ""))
      } finally {
        reorgLoading.value = false
      }
    }

    // ========== 货架图片辅助函数 ==========
    const catColors = ["#409EFF","#67C23A","#E6A23C","#F56C6C","#909399","#B37FEB","#36CFC9","#F2A8B8","#79BBFF","#B3E19B"]
    const catColorMap = {}
    let catColorIdx = 0
    const catColor = (name) => {
      if (!name) return "#909399"
      if (!catColorMap[name]) {
        catColorMap[name] = catColors[catColorIdx % catColors.length]
        catColorIdx++
      }
      return catColorMap[name]
    }

    const usageColorClass = (rate) => {
      if (rate >= 90) return "usage-danger"
      if (rate >= 60) return "usage-warning"
      return "usage-success"
    }

    const getLevelMats = (shelfId, level, locations) => {
      if (!locations) return []
      const map = {}
      locations.forEach(loc => {
        if (loc.shelf_id !== shelfId || loc.level !== level) return
        ;(loc.materials || []).forEach(m => {
          if (map[m.material_id]) {
            map[m.material_id].total_qty += m.quantity
            map[m.material_id].total_space += m.space_used
          } else {
            map[m.material_id] = { ...m, total_qty: m.quantity, total_space: m.space_used }
          }
        })
      })
      return Object.values(map)
    }

    const calcLevelHeight = (lv, allLevels) => {
      if (!allLevels || allLevels.length <= 3) return "56px"
      return Math.max(44, Math.min(80, 200 / allLevels.length)) + "px"
    }
    // =====================================

    onMounted(() => {
      loadData()
    })

    onUnmounted(() => {
      if (capacityChartInstance) capacityChartInstance.dispose()
      if (categoryChartInstance) categoryChartInstance.dispose()
    })

    return {
      selectedWarehouse, warehouseOptions, warehouses, summary,
      capacityChart, categoryChart, formatVolume, loadData, handleLocExpand,
      handleReorganize, reorgLoading,
      catColor, usageColorClass, getLevelMats, calcLevelHeight,
    }
  },
}
</script>

<style scoped>
.card-header { display: flex; justify-content: space-between; align-items: center; }
.header-right { display: flex; gap: 8px; align-items: center; }
.stat-row { margin-bottom: 16px; }
.stat-card { text-align: center; }
.stat-value { font-size: 28px; font-weight: 700; color: #409EFF; line-height: 1.2; }
.stat-label { font-size: 13px; color: #909399; margin-top: 4px; }
.chart-row { margin-bottom: 0; }
.chart-row .el-col { margin-bottom: 16px; }
.wh-header { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px; }
.wh-meta { font-size: 12px; color: #909399; margin-left: 12px; }
.wh-usage { display: flex; align-items: center; gap: 4px; font-size: 13px; color: #606266; }
.empty-tip { font-size: 12px; color: #909399; }
/* ===== 货架图片样式 ===== */
.shelf-visual-container { display: flex; flex-wrap: wrap; gap: 16px; margin-bottom: 16px; }
.shelf-frame { width: 280px; border: 2px solid #d9d9d9; border-radius: 8px; overflow: hidden; background: #fff; box-shadow: 0 1px 4px rgba(0,0,0,.06); flex-shrink: 0; }
.shelf-top { background: linear-gradient(135deg, #409EFF, #337ecc); color: #fff; padding: 8px 14px; font-weight: 700; font-size: 15px; display: flex; align-items: center; gap: 8px; }
.shelf-frame-meta { font-weight: 400; font-size: 11px; opacity: .8; }
.shelf-frame-rate { margin-left: auto; font-size: 13px; background: rgba(255,255,255,.2); padding: 1px 8px; border-radius: 10px; }
.shelf-body { padding: 4px 8px; }
.shelf-level { display: flex; align-items: stretch; border-bottom: 1px solid #f0f0f0; gap: 6px; min-height: 44px; }
.shelf-level:last-child { border-bottom: none; }
.lv-left { display: flex; align-items: center; gap: 6px; flex-shrink: 0; width: 170px; }
.lv-num { width: 22px; font-size: 11px; font-weight: 700; color: #606266; text-align: center; flex-shrink: 0; }
.lv-bar-col { flex: 1; display: flex; flex-direction: column; gap: 1px; min-width: 0; }
.lv-bar-track { height: 12px; background: #f0f0f0; border-radius: 6px; overflow: hidden; }
.lv-bar-fill { height: 100%; border-radius: 6px; transition: width .4s; min-width: 2px; }
.lv-bar-fill.usage-success { background: linear-gradient(90deg, #67C23A, #85ce61); }
.lv-bar-fill.usage-warning { background: linear-gradient(90deg, #E6A23C, #ebb563); }
.lv-bar-fill.usage-danger { background: linear-gradient(90deg, #F56C6C, #f78989); }
.lv-space-text { font-size: 10px; color: #909399; display: flex; align-items: center; white-space: nowrap; }
.lv-right { flex: 1; display: flex; align-items: center; min-width: 0; padding: 2px 0; }
.lv-materials { display: flex; flex-wrap: wrap; gap: 3px; align-items: center; }
.mat-pill { font-size: 10px; color: #fff; padding: 1px 6px; border-radius: 10px; max-width: 100px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; cursor: default; display: inline-block; }
.mat-more { background: #d9d9d9 !important; color: #606266; }
.lv-empty { font-size: 11px; color: #d9d9d9; font-style: italic; }
.usage-success { color: #67C23A; }
.usage-warning { color: #E6A23C; }
.usage-danger { color: #F56C6C; }
.text-danger { color: #F56C6C; }
.text-warning { color: #E6A23C; }
.text-success { color: #67C23A; }
</style>
