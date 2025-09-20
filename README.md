### 舆情简报项目结构
/testProblem---根目录
    |---main.py 主程序，使用FastAPI，创建了1.摘要抽取接口(localhost:8000/generate/briefing)
    |                                      2.结构化观点提取接口(localhost:8000/generate/structured)
    |---build_model.py,模型创建及接口调用函数
    |---fetch_data.py,调用第三方新闻API接口，示例中以聚合新闻API为例，并解析网页结果
    |---.env 存储有第三方新闻媒体接口网址以及API_key
    |----requirements.txt  依赖环境
    |----Dokerfile         Dokerfile文件，使用Docker Init自动生成
    |--tests--使用pytest创建的测试函数，待继续开发完成
        |----test_build_model.py  测试build_model.py的函数
        |----test_fetch_data.py   测试fetch_data.py的函数


