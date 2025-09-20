#新闻获取文章
import os
import logging
import httpx
import asyncio

from dotenv import load_dotenv
from fastapi import HTTPException
#设置全局日志
logger = logging.getLogger(__name__)
#读取默认配置
load_dotenv()
NEWS_API_KEY = os.getenv("NEWS_API_KEY")
NEWS_API_URL = os.getenv("NEWS_API_URL")
NEWS_LANGUAGE = os.getenv("NEWS_LANGUAGE")
NEWS_FETCH_TIME = float(os.getenv("NEWS_FETCH_TIME"))
'''
@params: topic, str，新闻主题
        max_articles, int 返回最大新闻数量
@func: 以聚合新闻API接口为例，采集特定主题新闻媒体数据
@Return contens, list, 采集的新闻报道内容
'''
async def fetch_news_articles(topic:str, max_articles:int):
    async with httpx.AsyncClient(timeout=NEWS_FETCH_TIME) as client:
        try:
            #构造params
            '''
            params = {
                'q': topic,
                'apiKey': NEWS_API_KEY,
                'pageSize': max_articles,
                'language': NEWS_LANGUAGE
            }
            '''
            #聚合财经新闻API接口示例
            params = {
                'key':NEWS_API_KEY,
                'num':max_articles,
                'word':topic
            }
            #发起请求
            response = await client.get(NEWS_API_URL, params = params)
            '''
            #检查响应是否正常
            response.raise_for_status()
            result = response.json()
            status = result.get("status")
            if status != 'ok':
                logger.info(f"新闻站点返回数据异常:{result.get('message')}")
                raise HTTPException(status_code=501, detail= f"新闻站点返回异常status：{status}")
            articles = result.get("articles", [])
            #articles内容解析
            if not articles:
                logger.info(f"未找到{topic}主题文章！")
                raise HTTPException(status_code=503,detail=f"未找到该主题{topic}新闻数据！")
            contens = []
            for i in range(nums):
                content = articles[i].get("content", "")
                if content:
                    contents.append(content)
            else:
                logger.info(f"第{i}条新闻数据解析异常-内容为空")
            return contents
            '''
            #以聚合新闻API为例
            if response.status_code == 200:
                response_json = response.json()
                result = response_json.get("result")
                #logger.info(f"result:{result}")
                newslist = result.get('newslist',[])
                #logger.info(f"newslist:{newslist}")
                contents = []
                for i in range(len(newslist)):
                    description = newslist[i].get('description','')
                    logger.info(f"description:{description}")
                    if description is None:
                        logger.info(f"第{i}条新闻数据解析异常-内容为空")
                    else:
                        contents.append(description)
                    return contents
            else:
                logger.info(f"新闻站点返回数据异常{response.get('reason')}")
                raise HTTPException(status_code=response.status_code, detail=f"新闻站点返回异常")
        except httpx.HTTPError as e:
            logger.error(f"新闻站点 {NEWS_API_URL} 请求错误：{str(e)}")
            raise HTTPException(status_code=503, detail=f"新闻站点URL:{NEWS_API_URL}获取失败")

        except Exception as e:
            #新闻数据非json格式
            logger.error(f"新闻数据异常：{str(e)}")
            raise HTTPException(status_code=500, detail = f"新闻数据异常{str(e)}")
'''
@param:contents,list, 内容列表
@func: 将多篇新闻报道拼接到起来
@return： fulltext, str, 拼接后的所有的新闻报道
'''
def get_article_content(contents):
    try:
        fulltext = "\n\n".join(contents)
        if fulltext:
            return fulltext
        else:
            logger.error("新闻数据解析异常-全部内容为空")
            raise HTTPException(status_code=502, detail="新闻数据解析异常-全部内容为空")
    except Exception as e:
        logger.error(f"新闻数据解析异常：{str(e)}")
        raise HTTPException(status_code=500, detail=f"新闻数据解析异常{str(e)}")

