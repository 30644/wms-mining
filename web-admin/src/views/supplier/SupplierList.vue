// filepath: web-admin/src/views/supplier/SupplierList.vue
<template>
  <div class="supplier-list">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>供应商列表</span>
          <el-button type="primary" @click="handleAdd">新增供应商</el-button>
        </div>
      </template>

      <!-- 搜索区域 -->
      <div class="search-area">
        <el-form :inline="true" :model="searchForm">
          <el-form-item label="供应商名称">
            <el-input
              v-model="searchForm.name"
              placeholder="请输入供应商名称"
              clearable
            />
          </el-form-item>
          <el-form-item label="状态">
            <el-select
              v-model="searchForm.status"
              placeholder="请选择"
              clearable
              style="width: 150px"
              @change="handleSearch"
            >
              <el-option label="启用" value="active" />
              <el-option label="禁用" value="inactive" />
            </el-select>
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="handleSearch">查询</el-button>
            <el-button @click="handleReset">重置</el-button>
          </el-form-item>
        </el-form>
      </div>

      <!-- 表格 -->
      <el-table :data="tableData" border stripe v-loading="loading">
        <el-table-column prop="code" label="供应商编码" width="120" sortable />
        <el-table-column prop="name" label="供应商名称" min-width="180" sortable />
        <el-table-column prop="contact" label="联系人" width="100" sortable />
        <el-table-column prop="phone" label="联系电话" width="130" sortable />
        <el-table-column prop="address" label="地址" min-width="200" sortable />
        <el-table-column prop="category" label="类别" width="100" sortable />
        <el-table-column prop="status" label="状态" width="80" sortable :filters="[{text:'启用',value:'active'},{text:'禁用',value:'inactive'}]" filter-placement="bottom">
          <template #default="{ row }">
            <el-tag
              :type="row.status === 'active' ? 'success' : 'info'"
              size="small"
            >
              {{ row.status === "active" ? "启用" : "禁用" }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="180" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleEdit(row)"
              >编辑</el-button
            >
            <el-button type="primary" link @click="handleView(row)"
              >详情</el-button
            >
            <el-button type="danger" link @click="handleDelete(row)"
              >删除</el-button
            >
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <div class="pagination">
        <el-pagination
          v-model:current-page="pagination.page"
          v-model:page-size="pagination.pageSize"
          :total="pagination.total"
          :page-sizes="[10, 20, 50, 100]"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="loadData"
          @current-change="loadData"
        />
      </div>
    </el-card>

    <!-- 新增/编辑对话框 -->
    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="600px">
      <el-form ref="formRef" :model="form" :rules="rules" label-width="100px">
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="供应商编码" prop="code">
              <el-input v-model="form.code" placeholder="请输入供应商编码" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="供应商名称" prop="name">
              <el-input v-model="form.name" placeholder="请输入供应商名称" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="联系人">
              <el-input v-model="form.contact" placeholder="请输入联系人" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="联系电话">
              <el-input v-model="form.phone" placeholder="请输入联系电话" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="地址">
          <el-input v-model="form.address" placeholder="请输入地址" />
        </el-form-item>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="类别">
              <el-select
                v-model="form.category"
                placeholder="请选择类别"
                style="width: 100%"
              >
                <el-option label="原材料" value="原材料" />
                <el-option label="辅料" value="辅料" />
                <el-option label="设备" value="设备" />
                <el-option label="服务" value="服务" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="状态">
              <el-radio-group v-model="form.status">
                <el-radio label="active">启用</el-radio>
                <el-radio label="inactive">禁用</el-radio>
              </el-radio-group>
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="备注">
          <el-input v-model="form.remark" type="textarea" rows="3" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, reactive, onMounted } from "vue";
import { ElMessage, ElMessageBox } from "element-plus";
import { supplierAPI } from "@/api/services";

export default {
  name: "SupplierList",
  setup() {
    const loading = ref(false);
    const tableData = ref([]);
    const dialogVisible = ref(false);
    const dialogTitle = ref("新增供应商");
    const formRef = ref(null);

    const searchForm = reactive({
      name: "",
      status: "",
    });

    const pagination = reactive({
      page: 1,
      pageSize: 10,
      total: 0,
    });

    const form = reactive({
      id: null,
      code: "",
      name: "",
      contact: "",
      phone: "",
      address: "",
      category: "",
      status: "active",
      remark: "",
    });

    const rules = {
      code: [{ required: true, message: "请输入供应商编码", trigger: "blur" }],
      name: [{ required: true, message: "请输入供应商名称", trigger: "blur" }],
    };

    const loadData = async () => {
      loading.value = true;
      try {
        const res = await supplierAPI.list({
          ...searchForm,
          page: pagination.page,
          page_size: pagination.pageSize,
        });
        tableData.value = res.data.list || [];
        pagination.total = res.data.total || 0;
      } catch (error) {
        console.error("加载失败:", error);
      } finally {
        loading.value = false;
      }
    };

    const handleSearch = () => {
      pagination.page = 1;
      loadData();
    };

    const handleReset = () => {
      Object.assign(searchForm, { name: "", status: "" });
      handleSearch();
    };

    const handleAdd = () => {
      dialogTitle.value = "新增供应商";
      Object.assign(form, {
        id: null,
        code: "",
        name: "",
        contact: "",
        phone: "",
        address: "",
        category: "",
        status: "active",
        remark: "",
      });
      dialogVisible.value = true;
    };

    const handleEdit = (row) => {
      dialogTitle.value = "编辑供应商";
      Object.assign(form, { ...row });
      dialogVisible.value = true;
    };

    const handleView = (row) => {
      dialogTitle.value = "供应商详情";
      Object.assign(form, { ...row });
      dialogVisible.value = true;
    };

    const handleDelete = async (row) => {
      try {
        await ElMessageBox.confirm("确定要删除该供应商吗？", "提示", {
          type: "warning",
        });
        await supplierAPI.delete(row.id);
        ElMessage.success("删除成功");
        loadData();
      } catch (error) {
        if (error !== "cancel") ElMessage.error("删除失败");
      }
    };

    const handleSubmit = async () => {
      const valid = await formRef.value.validate().catch(() => false);
      if (!valid) return;
      try {
        if (form.id) {
          await supplierAPI.update(form.id, form);
          ElMessage.success("更新成功");
        } else {
          await supplierAPI.create(form);
          ElMessage.success("创建成功");
        }
        dialogVisible.value = false;
        loadData();
      } catch (error) {
        ElMessage.error(form.id ? "更新失败" : "创建失败");
      }
    };

    onMounted(() => {
      loadData();
    });

    return {
      loading,
      tableData,
      searchForm,
      pagination,
      dialogVisible,
      dialogTitle,
      formRef,
      form,
      rules,
      handleSearch,
      handleReset,
      handleAdd,
      handleEdit,
      handleView,
      handleDelete,
      handleSubmit,
    };
  },
};
</script>

<style scoped>
.supplier-list {
  padding: 16px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.search-area {
  margin-bottom: 16px;
}

.pagination {
  margin-top: 16px;
  display: flex;
  justify-content: flex-end;
}
</style>
