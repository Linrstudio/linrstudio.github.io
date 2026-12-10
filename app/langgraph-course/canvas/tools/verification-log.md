# 画布代码生成验证记录

## day08_overview — 通过
- 课程来源：LangGraph 14 天实战课 Day 8：项目全景（示例 1）
- 退出码：0
- 生成文件：/home/hatch/workspace/.jarvis/idea-executions/94f6bf46-5c1e-4438-809c-b417f9aac54f/scratch/generated/day08_overview.py

```
>> clean_tag
>> analyze
>> chat
>> requirements
>> tapd
RAW_KEPT=2
DAY08_OK
```

## day09_data_layer — 通过
- 课程来源：LangGraph 14 天实战课 Day 9：数据层（示例 1）
- 退出码：0
- 生成文件：/home/hatch/workspace/.jarvis/idea-executions/94f6bf46-5c1e-4438-809c-b417f9aac54f/scratch/generated/day09_data_layer.py

```
CLEANED=2
PHONE_GONE=True
EMAIL_GONE=True
TAGS=3
MASKED_SAMPLE=我是小李，电话 [电话]，邮箱 [邮箱]，创建广告步骤太多
DAY09_OK
```

## day09_review — 通过
- 课程来源：LangGraph 14 天实战课 Day 9：数据层（示例 2，打标后人工复核）
- 退出码：0
- 生成文件：/home/hatch/workspace/.jarvis/idea-executions/94f6bf46-5c1e-4438-809c-b417f9aac54f/scratch/generated/day09_review.py

```
INTERRUPTED=True
REVIEWED=['定向设置', '操作复杂', '负面']
STORED=True
DAY09_REVIEW_OK
```

## day10_router — 通过
- 课程来源：LangGraph 14 天实战课 Day 10：分析层（示例 2，交叉分析的条件边）
- 退出码：0
- 生成文件：/home/hatch/workspace/.jarvis/idea-executions/94f6bf46-5c1e-4438-809c-b417f9aac54f/scratch/generated/day10_router.py

```
ROUTE single->single_dim EXPECT=single_dim
ROUTE compare->cross_compare EXPECT=cross_compare
ROUTE why->qual_deep_dive EXPECT=qual_deep_dive
DAY10_ROUTER_OK
```
