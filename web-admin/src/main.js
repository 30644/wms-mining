// filepath: web-admin/src/main.js
import { createApp } from "vue";
import App from "./App.vue";
import router from "./router";
import { createPinia } from "pinia";
import axios from "axios";
import ElementPlus from "element-plus";
import "element-plus/dist/index.css";
import "./styles/index.css";
import permission from "./directives/permission";

const pinia = createPinia();

// 配置axios
axios.defaults.baseURL =
  process.env.VUE_APP_API_BASE_URL || "";
axios.defaults.timeout = 30000;

// 请求拦截器 - 添加Token
axios.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem("wms_token");
    if (token) {
      config.headers["Authorization"] = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  },
);

// 响应拦截器 - 统一错误处理
axios.interceptors.response.use(
  (response) => {
    // blob下载直接返回
    if (response.config.responseType === "blob") {
      return response;
    }
    const res = response.data;
    if (res.code !== 0 && res.code !== 200) {
      ElementPlus.ElMessage.error(res.message || "请求失败");
      if (res.code === 401) {
        localStorage.removeItem("wms_token");
        localStorage.removeItem("wms_user");
        localStorage.removeItem("wms_permissions");
        router.push("/login");
      }
      return Promise.reject(new Error(res.message || "请求失败"));
    }
    return res;
  },
  (error) => {
    ElementPlus.ElMessage.error(error.message || "网络错误");
    return Promise.reject(error);
  },
);

const app = createApp(App);
app.config.globalProperties.$axios = axios;
app.use(router);
app.use(pinia);
app.use(ElementPlus);
app.directive("permission", permission);
app.mount("#app");
