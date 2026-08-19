import { Row, Col, Card, Statistic } from 'antd'

// 仪表盘（M1 占位骨架）：4 张统计卡 + 待办提示
const stats = [
  { title: '产品', value: 0 },
  { title: '案例', value: 0 },
  { title: '预约', value: 0 },
  { title: '简历', value: 0 },
]

export default function Dashboard() {
  return (
    <div>
      <h2 className="text-xl font-semibold mb-4 text-ink">仪表盘</h2>
      <Row gutter={16}>
        {stats.map((s) => (
          <Col xs={12} md={6} key={s.title}>
            <Card>
              <Statistic title={s.title} value={s.value} />
            </Card>
          </Col>
        ))}
      </Row>
      <p className="text-stone mt-6">
        内容管理（Banner / 产品 / 案例 / 新闻 / 招聘 / 关于）、预约工单、简历与系统管理模块将在
        M2 接入。
      </p>
    </div>
  )
}
