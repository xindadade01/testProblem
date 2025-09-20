#创建FastAPI应用
import logging
import asyncio

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel,Field

from build_model import build_summarizer, build_analyzer,generate_summary, generate_prompt,generate_aspect
from fetch_data import fetch_news_articles,get_article_content

#初始化全局日志记录
logger = logging.getLogger(__name__)
log_format=f'%(asctime)s - %(name)s - %(levelname)s - %(message)s'
file_handler = logging.handlers.RotatingFileHandler('./test.log',maxBytes=1024*1024, mode='a')
logging.basicConfig(
    level=logging.DEBUG,
    format=log_format,
    handlers=[file_handler])

#0.初始话
app = FastAPI()
# 加载模型
summarizer = None
aspect_analyzer = None
#1.事件启动，加载模型
@app.on_event("startup")
async def startup_event():
    #构建全局摘要大模型
    global summarizer
    summarizer = build_summarizer()
    if summarizer is None:
        logger.error(f"摘要大模型创建失败！")
    #构建观点分析大模型
    global aspect_analyzer
    aspect_analyzer = build_analyzer()
    if aspect_analyzer is None:
        logger.error(f"观点大模型创建失败！")
    
@app.on_event("shutdown")
async def shutdown_event():
    logger.info("正在关闭服务，释放资源")
    logger.info("服务已安全退出。")


#2.定义请求体类型,限制主题长度
#摘要&&结构化请求主题
class BriefingRequest(BaseModel):
    topic:str|None=Field(defaule=None, max_length = 100),
    max_articles:int = 5

#3.定义API端点
@app.post("/generate/briefing")
async def generate_briefing(request:BriefingRequest):
    try:
        #判断request
        if request.topic is None:
            logger.info("参数异常:请求topic 主题为空！")
            return {"error":"请求主题为空！"}
        if request.max_articles <= 0:
            logger.info("参数异常：请求文章数错误")
            return {"error": f"请求文章数{request.max_articles}错误"}

        #获取数据
        logger.info(f"启动新闻站点数据获取,主题{request.topic} , 数量{request.max_articles}")
        articles = await fetch_news_articles(request.topic, request.max_articles)
        articles_num = len(articles)
        articles_text = get_article_content(articles)
        logger.info(f"新闻站点数据：成功获取{articles_num}篇文章")

        #调用模型
        result_summary = generate_summary(summarizer, articles_text)
        if result_summary:
            return {"topic":request.topic,
                    "article_count":articles_num,
                    "summary":result_summary}
        else:
            logger.info(f"未从{articles_text}提取到摘要")
            return {"topic": request.topic,
                    "article_count": articles_num,
                    "summary": []}
    except Exception as e:
        logger.error(f"摘要提取发生错误{str(e)}")
        return {"error": f"摘要提取发生错误{str(e)}"}

#4./brief/structured 站点实现
@app.post("/generate/structured")
async def generate_structures(request:BriefingRequest):
    try:
        #判断request
        if request.topic is None:
            logger.info("参数异常:请求topic 主题为空！")
            return {"error":"请求主题为空！"}
        if request.max_articles <= 0:
            logger.info("参数异常：请求文章数错误")
            return {"error": f"请求文章数{request.max_articles}错误"}

        #获取数据
        logger.info(f"启动新闻站点数据获取,主题{request.topic} , 数量{request.max_articles}")
        articles = await fetch_news_articles(request.topic, request.max_articles)
        articles_num = len(articles)
        articles_text = get_article_content(articles)
        logger.info(f"新闻站点数据：成功获取{articles_num}篇文章")

        #prompt模板构建
        prompt_text = generate_prompt(articles_text)
        if prompt_text is None:
            return {"error":"未获取到新闻数据"}
        datas = generate_aspect(aspect_analyzer, prompt_text)
        logger.info(f"datas:{datas}")
        if datas:
            positive_aspect = datas["positive_aspect"]
            negative_aspect = datas["negative_aspect"]
            suggestion = datas["suggestion"]
            return {"正面意见":positive_aspect,
                    "负面关切":negative_aspect,
                    "建设性建议":suggestion
                    }
        else:
            logger.info(f"未从{articles_text}提取到观点")
            return {"正面意见":[],
                    "负面关切":[],
                    "建设性建议":[]
                    }
    except Exception as e:
        logger.error(f"观点提取发生错误{str(e)}")
        return {"error":f"观点提取发生错误{str(e)}"}
