#调用大模型
import os
import logging
from transformers import pipeline,MT5Config,AutoTokenizer

#1.初始化全局日志记录器
logger = logging.getLogger(__name__)
SUMMARY_MAX_INPUT_LENGTH = 512
'''
@func 使用huggingface transformers库的pipeline函数，创建摘要大模型示例
@param: modelpath, str ,模型存储路径
@return:model
'''
# 创建摘要大模型
def build_summarizer(modelpath="csebuetnlp/mT5-small"):
    try:
        #获取模型最大输入长度
        logger.info("读取模型最长输入token")
        config = MT5Config.from_pretrained(modelpath)
        global SUMMARY_MAX_INPUT_LENGTH
        SUMMARY_MAX_INPUT_LENGTH = config.max_position_embeddings
        logger.info(f"{modelpath}模型最大输入长度为{SUMMARY_MAX_INPUT_LENGTH} Token")

        '''
        logger.info("构建模型自动分词器")
        global tokenizer
        tokenizer = AutoTokenizer.from_pretrained(model_path)
        logger.info(f"模型自动分词器构建成功，{tokenizer}")
        '''
        logger.info("正在加载摘要模型")
        summarizer = pipeline("summarization", model = modelpath)
        logger.info(f"加载摘要模型 {modelpath} 成功")
        return summarizer
    except Exception as e:
        logger.error(f"摘要模型加载出现错误: {str(e)}")
        raise Exception(f"摘要模型加载出现错误: str(e)")
'''
@func 使用huggingface transformers库的pipeline函数，创建观点大模型示例
@param: modelpath, str ,模型存储路径
@return:model
'''
def build_analyzer(modelpath="csebuetnlp/mT5-small"):
    try:
        logger.info("正在加载观点摘要模型")
        summarizer = pipeline("text-generation", model = modelpath,)
        logger.info(f"加载观点模型 {modelpath} 成功")
        return summarizer
    except Exception as e:
        logger.error(f"观点模型加载出现错误: {str(e)}")
        raise Exception(f"观点模型加载出现错误: str(e)")
'''
@func 调用摘要大模型，提取新闻内容（text）的摘要，默认设置最长200，最短50.
'''
def generate_summary(model_summary, text, max_len=200, min_len=50, do_sample=False):
    try:
        global SUMMARY_MAX_INPUT_LENGTH
        if len(text) >= SUMMARY_MAX_INPUT_LENGTH:
            logger.info(f"输入文本长度{len(text)} 超过 模型最大长度 {SUMMARY_MAX_INPUT_LENGTH}")
            text = text[:SUMMARY_MAX_INPUT_LENGTH*2]
        summary = model_summary(
                text,
                max_length=max_len,
                min_length=min_len,
                do_sample=do_sample
                )
        if final_summary:
            final_summary = summary[0]['summary_text']
            logger.info(f"摘要任务抽取完成：{final_summary}")
            return final_summary
        else:
            logger.error(f"摘要模型抽取失败")
            return None
    except Exception as e:
        logger.error(f"摘要模型抽取错误：{str(e)}")
        return None

'''
@func 调用摘要大模型，使用prom工程.提取新闻内容（text）的三类观点，并按照promot模板（promot_text）提示格式输出，
    输出最大长度默认为500，最小默认为50；生成失败，则返回None
'''
def generate_aspect(model_analyzer, promt_text, max_len=500, min_len=50, do_sample=False):
    try:
        aspects = model_analyzer(
            promt_text,
            max_length=max_len,
            min_length=min_len,
            do_sample=do_sample
        )
        if aspects:
            final_aspects = aspects[0]['generated_text']
            logger.info(f"观点任务抽取完成：{final_aspects}")
            return final_aspects
        else:
            logger.error(f"观点抽取摘要失败")
            return None
    except Exception as e:
        logger.error(f"观点模型错误：{str(e)}")
        return None

'''
@func one-shot, 构造promot模版
'''
def generate_prompt(text:str):
    if text is None:
        logger.error(f"带抽取观点的文章不存在，article: {text}")
        return None
    """
    构造结构化提示词模板
    """
    sample_new= "在北京友谊医院，AI能帮医生写病历。\
        今年5月，云知声门诊病历生成系统在北京友谊医院应用。\
        该系统能在复杂的医院环境中识别医患对话，精准捕捉关键信息，分离医患角色，并从中剔除与病情无关的内容， \
        生成专业术语表达的信息摘要，以及符合病历书写规范要求的门诊电子病历。数据显示，在门诊病历生成系统的帮助下，北京友谊医院相关科室门诊病例录入效率大幅提升，医生问诊时间大幅缩短。\
        法律风险不容忽视。由于算法透明度不足，患者无法了解医疗人工智能是如何得出诊断结论的，导致其知情权和选择权无法得到充分保障，可能会侵犯患者的知情同意权和自主决定权。\
        因此，完善相关法律框架迫在眉睫。只有建立健全法律框架和监管机制，明确医疗大模型的责任归属和数据使用规范，才能在推动医疗人工智能发展的同时，切实保障患者的合法权益。"
    task = f"# 任务说明 \
        你需要分析以下文本内容, 提取并分类三种类型的观点：\
        1.正面意见：积极评价、优势、成就、利好信息 \
        2.负面关切：问题、风险、不足、批评意见 \
        3.建设性建议：改进方案、政策建议、未来方向、可行性计划 \
        "
    output = f"# 输出要求 \
        - 必须返回JSON格式，包含三个数组字段：'positive_aspect'、'negative_aspect'、'suggestion'\
        - 每个字段值为字符串数组，每个字符串是独立观点,每个数组最多包括5个独立观点\
        - 若某类观点不存在，对应数组为空[] \
        - 严格遵循JSON语法，不包含任何额外文本或解释"
    sample = f"#任务说明 \
        你需要分析以下文本内容： \
        {sample_new}\n" + "提取并分类三种类型的观点：\
        1.正面意见：积极评价、优势、成就、利好信息 \
        2.负面关切：问题、风险、不足、批评意见 \
        3.建设性建议：改进方案、政策建议、未来方向、可行性计划\
        #输出样例:{aspect:{'positive_aspect': ['AI提升医疗效率'],\
                         'negative_aspect': ['侵犯患者知情权'], \
                         'suggestion': ['加强AI法律监管机制']}}"
    ask = f"请分析一下文本内容：{text}$$"
    prompt = task + output + sample + ask
    return prompt
    pass