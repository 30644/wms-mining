<template>
  <div class="profile-page">
    <el-row gutter="20">
      <el-col :span="8">
        <el-card>
          <div class="card-header">
            <span>个人信息</span>
          </div>
          <el-descriptions column="1" border>
            <el-descriptions-item label="用户名">{{
              user.username || "-"
            }}</el-descriptions-item>
            <el-descriptions-item label="姓名">{{
              user.real_name || "-"
            }}</el-descriptions-item>
            <el-descriptions-item label="角色">{{
              user.role || "-"
            }}</el-descriptions-item>
            <el-descriptions-item label="部门">{{
              user.department || "未设置"
            }}</el-descriptions-item>
            <el-descriptions-item label="邮箱">{{
              user.email || "未设置"
            }}</el-descriptions-item>
            <el-descriptions-item label="手机号">{{
              user.phone || "未设置"
            }}</el-descriptions-item>
            <el-descriptions-item label="最后登录">{{
              user.last_login_at || "无"
            }}</el-descriptions-item>
            <el-descriptions-item label="创建时间">{{
              user.created_at || "无"
            }}</el-descriptions-item>
          </el-descriptions>
        </el-card>
      </el-col>

      <el-col :span="16">
        <el-card>
          <div class="card-header">
            <span>修改密码</span>
          </div>
          <el-form
            :model="passwordForm"
            :rules="rules"
            ref="passwordFormRef"
            label-width="120px"
          >
            <el-form-item label="旧密码" prop="old_password">
              <el-input
                v-model="passwordForm.old_password"
                type="password"
                autocomplete="current-password"
                placeholder="请输入旧密码"
              />
            </el-form-item>
            <el-form-item label="新密码" prop="new_password">
              <el-input
                v-model="passwordForm.new_password"
                type="password"
                autocomplete="new-password"
                placeholder="请输入新密码"
              />
            </el-form-item>
            <el-form-item label="确认密码" prop="confirm_password">
              <el-input
                v-model="passwordForm.confirm_password"
                type="password"
                autocomplete="new-password"
                placeholder="请再次输入新密码"
              />
            </el-form-item>
            <el-form-item>
              <el-button
                type="primary"
                @click="handleChangePassword"
                :loading="loading"
                >保存修改</el-button
              >
              <el-button @click="resetForm">重置</el-button>
            </el-form-item>
          </el-form>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script>
import { ref, reactive, onMounted } from "vue";
import { useRouter } from "vue-router";
import { useStore } from "@/stores";
import { ElMessage } from "element-plus";
import { authAPI } from "@/api/services";

export default {
  name: "Profile",
  setup() {
    const router = useRouter();
    const store = useStore();
    const passwordFormRef = ref(null);
    const loading = ref(false);
    const user = reactive({
      username: store.user?.username || "",
      real_name: store.user?.real_name || "",
      role: store.user?.role || "",
      email: store.user?.email || "",
      department: store.user?.department || "",
      phone: store.user?.phone || "",
      last_login_at: "",
      created_at: "",
    });

    const passwordForm = reactive({
      old_password: "",
      new_password: "",
      confirm_password: "",
    });

    const rules = {
      old_password: [
        { required: true, message: "请输入旧密码", trigger: "blur" },
      ],
      new_password: [
        { required: true, message: "请输入新密码", trigger: "blur" },
        { min: 6, message: "新密码至少包含6位", trigger: "blur" },
      ],
      confirm_password: [
        { required: true, message: "请确认新密码", trigger: "blur" },
        {
          validator: (rule, value, callback) => {
            if (value !== passwordForm.new_password) {
              callback(new Error("两次输入的密码不一致"));
            } else {
              callback();
            }
          },
          trigger: "blur",
        },
      ],
    };

    const loadUserInfo = async () => {
      try {
        const res = await authAPI.getUserInfo();
        const data = res.data;
        if (data) {
          user.username = data.username || user.username;
          user.real_name = data.real_name || user.real_name;
          user.role = data.role || user.role;
          user.email = data.email || user.email;
          user.department = data.department || user.department;
          user.phone = data.phone || user.phone;
          user.last_login_at = data.last_login_at || user.last_login_at;
          user.created_at = data.created_at || user.created_at;
        }
      } catch (error) {
        console.error("获取用户信息失败", error);
      }
    };

    const handleChangePassword = async () => {
      if (!passwordFormRef.value) return;
      passwordFormRef.value.validate(async (valid) => {
        if (!valid) return;
        if (passwordForm.new_password !== passwordForm.confirm_password) {
          ElMessage.error("两次输入的新密码不一致");
          return;
        }

        loading.value = true;
        try {
          await authAPI.changePassword({
            old_password: passwordForm.old_password,
            new_password: passwordForm.new_password,
            confirm_password: passwordForm.confirm_password,
          });
          ElMessage.success("密码修改成功，请重新登录");
          store.logout();
          router.push("/login");
        } catch (error) {
          ElMessage.error(error.message || "修改密码失败");
          console.error("修改密码失败", error);
        } finally {
          loading.value = false;
        }
      });
    };

    const resetForm = () => {
      passwordForm.old_password = "";
      passwordForm.new_password = "";
      passwordForm.confirm_password = "";
      passwordFormRef.value?.clearValidate();
    };

    onMounted(() => {
      loadUserInfo();
    });

    return {
      user,
      passwordFormRef,
      passwordForm,
      rules,
      loading,
      handleChangePassword,
      resetForm,
    };
  },
};
</script>

<style scoped>
.card-header {
  font-size: 16px;
  font-weight: 600;
  margin-bottom: 20px;
}
.profile-page {
  padding: 20px;
}
</style>
