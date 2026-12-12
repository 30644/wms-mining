import axios from 'axios';const BASE=uni.getStorageSync('api_base_url')||'http://localhost:8765';const s=axios.create({baseURL:BASE,timeout:30000})
s.interceptors.request.use(c=>{const t=uni.getStorageSync('wms_token');if(t)c.headers.Authorization='Bearer '+t;return c})
s.interceptors.response.use(r=>{const d=r.data;if(d.code==null)return r;if(d.code===0||d.code===200)return r.data;if(d.code===401){uni.removeStorageSync('wms_token');uni.reLaunch({url:'/pages/login/login'})};return Promise.reject(new Error(d.message||'fail'))},e=>{if(e.response?.status===401){uni.removeStorageSync('wms_token');uni.reLaunch({url:'/pages/login/login'})};return Promise.reject(new Error(e.response?.data?.message||e.message))})
export default s
export const authAPI={login:d=>s.post('/api/auth/login',d)}
export const materialAPI={list:p=>s.get('/api/materials',{params:p}),emergency:()=>s.get('/api/materials/emergency')}
export const inventoryAPI={query:p=>s.get('/api/inventory/query',{params:p})}
export const inboundAPI={list:p=>s.get('/api/inbound-business/orders',{params:p}),create:d=>s.post('/api/inbound-business/orders',d)}
export const outboundAPI={list:p=>s.get('/api/outbound-business/orders',{params:p})}
export const requestAPI={list:p=>s.get('/api/requests/material-requests',{params:p}),create:d=>s.post('/api/requests/material-requests',d)}
export const approvalAPI={list:p=>s.get('/api/approval/list',{params:p}),approve:(id,d)=>s.post('/api/approval/'+id+'/approve',d)}
export const reportAPI={dashboard:()=>s.get('/api/report/dashboard')}
export const backupAPI={list:()=>s.get('/api/backup/list'),create:()=>s.post('/api/backup/create')}
