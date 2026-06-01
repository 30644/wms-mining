<template>
  <div class="equipment-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>设备管理</span>
          <el-button type="primary" @click="openCreateDialog">新增设备</el-button>
        </div>
      </template>

      <!-- 搜索 -->
      <el-form :inline="true" class="search-form">
        <el-form-item>
          <el-input v-model="searchText" placeholder="搜索设备名称或编码" clearable @keyup.enter="loadList" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadList">查询</el-button>
        </el-form-item>
      </el-form>

      <!-- 表格 -->
      <el-table :data="list" border stripe v-loading="loading">
        <el-table-column prop="code" label="设备编码" width="120" />
        <el-table-column prop="name" label="设备名称" min-width="140" />
        <el-table-column prop="model" label="型号" width="120" />
        <el-table-column prop="location_desc" label="位置" width="140" />
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="statusTagType(row.status)" size="small">{{ statusLabel(row.status) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="spare_count" label="备件数" width="70" align="center" />
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" size="small" @click="openSpareDialog(row)">备件</el-button>
            <el-button link type="primary" size="small" @click="openEditDialog(row)">编辑</el-button>
            <el-button link type="danger" size="small" @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <el-pagination
        v-model:current-page="page"
        :page-size="pageSize"
        :total="total"
        layout="total, prev, pager, next"
        @current-change="loadList"
        class="pagination"
      />
    </el-card>

    <!-- 新增/编辑对话框 -->
    <el-dialog v-model="formVisible" :title="isEdit ? '编辑设备' : '新增设备'" width="500px">
      <el-form :model="form" label-width="100px">
        <el-form-item label="设备编码" required>
          <el-input v-model="form.code" :disabled="isEdit" placeholder="唯一编码" />
        </el-form-item>
        <el-form-item label="设备名称" required>
          <el-input v-model="form.name" placeholder="设备名称" />
        </el-form-item>
        <el-form-item label="型号">
          <el-input v-model="form.model" placeholder="设备型号" />
        </el-form-item>
        <el-form-item label="安装位置">
          <el-input v-model="form.location_desc" placeholder="所在区域/位置" />
        </el-form-item>
        <el-form-item label="运行状态">
          <el-select v-model="form.status" style="width:100%">
            <el-option label="运行中" value="running" />
            <el-option label="停机" value="stopped" />
            <el-option label="维修中" value="maintenance" />
            <el-option label="已报废" value="scrapped" />
          </el-select>
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="form.description" type="textarea" :rows="3" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="formVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSave" :loading="saving">保存</el-button>
      </template>
    </el-dialog>

    <!-- 备件管理抽屉 -->
    <el-drawer v-model="spareVisible" :title="`备件管理 - ${spareEquipment?.name || ''}`" size="400px">
      <template #default>
        <el-button type="primary" size="small" @click="openAddSpareDialog" style="margin-bottom:12px">
          添加备件
        </el-button>
        <el-table :data="spareParts" border stripe max-height="500" v-loading="spareLoading">
          <el-table-column prop="material_code" label="编码" width="100" />
          <el-table-column prop="material_name" label="备件名称" min-width="120" />
          <el-table-column prop="quantity" label="用量" width="60" align="center" />
          <el-table-column prop="remark" label="备注" width="120" />
          <el-table-column label="操作" width="60" align="center">
            <template #default="{ row }">
              <el-button link type="danger" size="small" @click="handleDeleteSpare(row)">删除</el-button>
            </template>
          </el-table-column>
        </el-table>
        <el-empty v-if="!spareLoading && spareParts.length === 0" description="暂无备件关联" />
      </template>
    </el-drawer>

    <!-- 添加备件对话框 -->
    <el-dialog v-model="addSpareVisible" title="添加备件" width="400px">
      <el-form :model="spareForm" label-width="80px">
        <el-form-item label="物料">
          <el-autocomplete
            v-model="spareForm.searchText"
            :fetch-suggestions="searchMaterials"
            placeholder="搜索物料"
            style="width:100%"
            @select="spareForm.material_id = $event.id; spareForm.material_name = $event.name"
          />
        </el-form-item>
        <el-form-item label="物料ID">
          <el-input v-model="spareForm.material_id" disabled />
        </el-form-item>
        <el-form-item label="用量">
          <el-input-number v-model="spareForm.quantity" :min="1" style="width:100%" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="spareForm.remark" placeholder="如：更换周期" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="addSpareVisible = false">取消</el-button>
        <el-button type="primary" @click="handleAddSpare" :loading="spareSaving">确认</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, reactive, onMounted } from "vue";
import { ElMessage, ElMessageBox } from "element-plus";
import { equipmentAPI, materialAPI } from "@/api/services";

const STATUS_MAP = {
  running: { label: "运行中", tag: "success" },
  stopped: { label: "停机", tag: "warning" },
  maintenance: { label: "维修中", tag: "danger" },
  scrapped: { label: "已报废", tag: "info" },
};

export default {
  name: "EquipmentList",
  setup() {
    const loading = ref(false);
    const saving = ref(false);
    const list = ref([]);
    const total = ref(0);
    const page = ref(1);
    const pageSize = ref(20);
    const searchText = ref("");
    const formVisible = ref(false);
    const isEdit = ref(false);
    const editId = ref(null);
    const form = reactive({
      code: "", name: "", model: "", location_desc: "",
      status: "running", description: "",
    });
    const spareVisible = ref(false);
    const spareLoading = ref(false);
    const spareEquipment = ref(null);
    const spareParts = ref([]);
    const addSpareVisible = ref(false);
    const spareSaving = ref(false);
    const spareForm = reactive({
      searchText: "", material_id: null, material_name: "", quantity: 1, remark: "",
    });

    const statusTagType = (s) => STATUS_MAP[s]?.tag || "info";
    const statusLabel = (s) => STATUS_MAP[s]?.label || s;

    const loadList = async () => {
      loading.value = true;
      try {
        const res = await equipmentAPI.list({
          search: searchText.value || undefined,
          skip: (page.value - 1) * pageSize.value,
          limit: pageSize.value,
        });
        list.value = res.data?.list || [];
        total.value = res.data?.total || 0;
      } catch (e) {
        ElMessage.error(e.message || "加载失败");
      } finally {
        loading.value = false;
      }
    };

    const openCreateDialog = () => {
      isEdit.value = false;
      editId.value = null;
      form.code = ""; form.name = ""; form.model = ""; form.location_desc = "";
      form.status = "running"; form.description = "";
      formVisible.value = true;
    };

    const openEditDialog = (row) => {
      isEdit.value = true;
      editId.value = row.id;
      form.code = row.code;
      form.name = row.name;
      form.model = row.model || "";
      form.location_desc = row.location_desc || "";
      form.status = row.status || "running";
      form.description = row.description || "";
      formVisible.value = true;
    };

    const handleSave = async () => {
      if (!form.code || !form.name) {
        ElMessage.warning("设备编码和名称为必填");
        return;
      }
      saving.value = true;
      try {
        if (isEdit.value) {
          await equipmentAPI.update(editId.value, {
            name: form.name, model: form.model, location_desc: form.location_desc,
            status: form.status, description: form.description,
          });
          ElMessage.success("更新成功");
        } else {
          await equipmentAPI.create({
            code: form.code, name: form.name, model: form.model,
            location_desc: form.location_desc, status: form.status, description: form.description,
          });
          ElMessage.success("创建成功");
        }
        formVisible.value = false;
        loadList();
      } catch (e) {
        ElMessage.error(e.message || "保存失败");
      } finally {
        saving.value = false;
      }
    };

    const handleDelete = async (row) => {
      try {
        await ElMessageBox.confirm(`确定删除设备「${row.name}」？关联的备件数据将一并删除。`, "确认");
      } catch { return; }
      try {
        await equipmentAPI.delete(row.id);
        ElMessage.success("删除成功");
        loadList();
      } catch (e) {
        ElMessage.error(e.message || "删除失败");
      }
    };

    const openSpareDialog = async (row) => {
      spareEquipment.value = row;
      spareVisible.value = true;
      spareLoading.value = true;
      try {
        const res = await equipmentAPI.getDetail(row.id);
        spareParts.value = res.data?.spare_parts || [];
      } catch (e) {
        ElMessage.error(e.message || "加载备件失败");
      } finally {
        spareLoading.value = false;
      }
    };

    const searchMaterials = async (query, cb) => {
      if (!query || query.length < 1) { cb([]); return; }
      try {
        const res = await materialAPI.list({ search: query, page: 1, page_size: 20 });
        const list = (res.data?.list || []).map((m) => ({
          value: `${m.name} (${m.code || ""})`,
          id: m.id, name: m.name,
        }));
        cb(list);
      } catch { cb([]); }
    };

    const openAddSpareDialog = () => {
      spareForm.searchText = "";
      spareForm.material_id = null;
      spareForm.material_name = "";
      spareForm.quantity = 1;
      spareForm.remark = "";
      addSpareVisible.value = true;
    };

    const handleAddSpare = async () => {
      if (!spareForm.material_id) {
        ElMessage.warning("请先选择物料");
        return;
      }
      spareSaving.value = true;
      try {
        await equipmentAPI.addSparePart(spareEquipment.value.id, {
          material_id: spareForm.material_id,
          quantity: spareForm.quantity,
          remark: spareForm.remark,
        });
        ElMessage.success("添加成功");
        addSpareVisible.value = false;
        // Reload spare parts
        const res = await equipmentAPI.getDetail(spareEquipment.value.id);
        spareParts.value = res.data?.spare_parts || [];
      } catch (e) {
        ElMessage.error(e.message || "添加失败");
      } finally {
        spareSaving.value = false;
      }
    };

    const handleDeleteSpare = async (row) => {
      try {
        await ElMessageBox.confirm("确定移除该备件关联？", "确认");
      } catch { return; }
      try {
        await equipmentAPI.deleteSparePart(row.id);
        ElMessage.success("移除成功");
        spareParts.value = spareParts.value.filter((p) => p.id !== row.id);
      } catch (e) {
        ElMessage.error(e.message || "删除失败");
      }
    };

    onMounted(() => { loadList(); });

    return {
      loading, saving, list, total, page, pageSize, searchText,
      formVisible, isEdit, form,
      spareVisible, spareLoading, spareEquipment, spareParts,
      addSpareVisible, spareSaving, spareForm,
      statusTagType, statusLabel,
      loadList, openCreateDialog, openEditDialog, handleSave, handleDelete,
      openSpareDialog, searchMaterials, openAddSpareDialog, handleAddSpare, handleDeleteSpare,
    };
  },
};
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.search-form { margin-bottom: 8px; }
.pagination { margin-top: 16px; justify-content: center; }
</style>
