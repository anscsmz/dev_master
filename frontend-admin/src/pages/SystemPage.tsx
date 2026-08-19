import { useEffect, useState } from 'react'
import { Tabs, Table, Button, Modal, Form, Input, Select, Tag, Switch, Checkbox, message, Space } from 'antd'
import request from '../lib/request'

// 权限点字典（与后端 schemas/system.PERM_POINTS 一致）
const PERM_GROUPS: { label: string; points: { value: string; label: string }[] }[] = [
  { label: 'Banner', points: [{ value: 'banner:read', label: '读' }, { value: 'banner:write', label: '写' }] },
  { label: '产品', points: [{ value: 'product:read', label: '读' }, { value: 'product:write', label: '写' }] },
  { label: '案例', points: [{ value: 'case:read', label: '读' }, { value: 'case:write', label: '写' }] },
  { label: '新闻', points: [{ value: 'news:read', label: '读' }, { value: 'news:write', label: '写' }] },
  { label: '关于', points: [{ value: 'site:write', label: '写' }] },
  { label: '预约', points: [{ value: 'appt:read', label: '读' }, { value: 'appt:write', label: '写' }] },
  { label: '招聘', points: [{ value: 'job:read', label: '读' }, { value: 'job:write', label: '写' }] },
  { label: '简历', points: [{ value: 'resume:read', label: '读' }, { value: 'resume:write', label: '写' }] },
]

// 系统管理：管理员 Tab + 角色权限 Tab（仅超级管理员可操作）
export default function SystemPage() {
  const [admins, setAdmins] = useState<any[]>([])
  const [roles, setRoles] = useState<any[]>([])
  const [selRole, setSelRole] = useState<number | null>(null)
  const [permChecked, setPermChecked] = useState<string[]>([])
  const [open, setOpen] = useState(false)
  const [saving, setSaving] = useState(false)
  const [adminForm] = Form.useForm()

  const load = async () => {
    try {
      const [a, r] = await Promise.all([
        request.get('/admin/admins'),
        request.get('/admin/roles'),
      ])
      setAdmins((a as any[]) || [])
      setRoles((r as any[]) || [])
      if (r && r.length && selRole === null) {
        setSelRole(r[0].id)
        setPermChecked(r[0].permissions || [])
      }
    } catch {
      /* 无权限时静默 */
    }
  }

  useEffect(() => {
    load()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  const selectRole = (id: number) => {
    setSelRole(id)
    const role = roles.find((r) => r.id === id)
    setPermChecked(role?.permissions || [])
  }

  const savePerm = async () => {
    if (!selRole) return
    setSaving(true)
    try {
      await request.put(`/admin/roles/${selRole}`, { permissions: permChecked })
      message.success('权限已保存')
      load()
    } catch (e: any) {
      message.error(e?.response?.data?.message || '保存失败')
    } finally {
      setSaving(false)
    }
  }

  const toggleAdmin = async (row: any) => {
    try {
      await request.put(`/admin/admins/${row.id}`, { is_activate: !row.is_activate })
      message.success(row.is_activate ? '已禁用' : '已启用')
      load()
    } catch (e: any) {
      message.error(e?.response?.data?.message || '操作失败')
    }
  }

  const createAdmin = async () => {
    const v = await adminForm.validateFields()
    setSaving(true)
    try {
      await request.post('/admin/admins', v)
      message.success('管理员已创建')
      setOpen(false)
      adminForm.resetFields()
      load()
    } catch (e: any) {
      message.error(e?.response?.data?.message || '创建失败')
    } finally {
      setSaving(false)
    }
  }

  const adminCols = [
    { title: '用户名', dataIndex: 'username', width: 120 },
    { title: '姓名', dataIndex: 'name', render: (v: string) => v || '-' },
    { title: '角色', dataIndex: 'role_name', width: 110, render: (v: string) => (v ? <Tag color="gold">{v}</Tag> : '-') },
    { title: '手机', dataIndex: 'phone', width: 130, render: (v: string) => v || '-' },
    { title: '部门', dataIndex: 'department_name', width: 100, render: (v: string) => v || '-' },
    {
      title: '状态', dataIndex: 'is_activate', width: 90,
      render: (v: boolean) => (v ? <Tag color="green">启用</Tag> : <Tag>禁用</Tag>),
    },
    {
      title: '操作', key: '_op', width: 100,
      render: (_: any, r: any) => (
        <Button size="small" type="link" danger={r.is_activate} onClick={() => toggleAdmin(r)}>
          {r.is_activate ? '禁用' : '启用'}
        </Button>
      ),
    },
  ]

  const selectedRole = roles.find((r) => r.id === selRole)

  return (
    <div>
      <h2 style={{ margin: '0 0 16px', fontSize: 20, fontWeight: 600 }}>系统管理</h2>
      <Tabs
        items={[
          {
            key: 'admins',
            label: '管理员',
            children: (
              <div>
                <div style={{ marginBottom: 12 }}>
                  <Button type="primary" onClick={() => setOpen(true)}>新建管理员</Button>
                </div>
                <Table rowKey="id" columns={adminCols} dataSource={admins} pagination={false} scroll={{ x: 'max-content' }} />
              </div>
            ),
          },
          {
            key: 'roles',
            label: '角色权限',
            children: (
              <div style={{ display: 'flex', gap: 24 }}>
                {/* 左：角色列表 */}
                <div style={{ width: 200, borderRight: '1px solid #efe9e0', paddingRight: 16 }}>
                  {roles.map((r) => (
                    <div
                      key={r.id}
                      onClick={() => selectRole(r.id)}
                      style={{
                        padding: '10px 12px',
                        borderRadius: 6,
                        cursor: 'pointer',
                        marginBottom: 4,
                        background: selRole === r.id ? '#f7f1e8' : 'transparent',
                        borderRight: selRole === r.id ? '3px solid #b8915a' : '3px solid transparent',
                        fontWeight: selRole === r.id ? 600 : 400,
                      }}
                    >
                      {r.name}
                    </div>
                  ))}
                </div>
                {/* 右：权限点复选框 */}
                <div style={{ flex: 1 }}>
                  <div style={{ marginBottom: 8, color: '#6b6155' }}>
                    当前角色：{selectedRole?.name || '-'}（勾选即授予对应权限；* 表示全部）
                  </div>
                  {selectedRole?.permissions?.includes('*') ? (
                    <div style={{ color: '#6b6155', padding: 12, background: '#faf7f2', borderRadius: 6 }}>
                      超级管理员拥有全部权限，无需配置。
                    </div>
                  ) : (
                    <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
                      {PERM_GROUPS.map((g) => (
                        <div key={g.label} style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
                          <span style={{ width: 56, fontWeight: 600 }}>{g.label}</span>
                          <Checkbox.Group
                            options={g.points}
                            value={permChecked}
                            onChange={(v) => setPermChecked(v as string[])}
                          />
                        </div>
                      ))}
                      <div style={{ marginTop: 8 }}>
                        <Button type="primary" loading={saving} onClick={savePerm}>保存权限</Button>
                      </div>
                    </div>
                  )}
                </div>
              </div>
            ),
          },
        ]}
      />

      <Modal
        title="新建管理员"
        open={open}
        onOk={createAdmin}
        confirmLoading={saving}
        onCancel={() => setOpen(false)}
        width={480}
      >
        <Form form={adminForm} layout="vertical" style={{ marginTop: 8 }}>
          <Form.Item name="username" label="用户名" rules={[{ required: true, min: 3, message: '至少 3 位' }]}>
            <Input placeholder="登录名" />
          </Form.Item>
          <Form.Item name="password" label="初始密码" rules={[{ required: true, min: 6, message: '至少 6 位' }]}>
            <Input.Password placeholder="≥6 位" />
          </Form.Item>
          <Form.Item name="name" label="姓名">
            <Input />
          </Form.Item>
          <Form.Item name="role_id" label="角色" rules={[{ required: true, message: '请选择角色' }]}>
            <Select
              placeholder="选择角色"
              options={roles.map((r) => ({ value: r.id, label: r.name }))}
            />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  )
}
