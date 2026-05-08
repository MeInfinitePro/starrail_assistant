import ast
from langchain_community.document_loaders.json_loader import JSONLoader
from langchain_core.messages import HumanMessage, SystemMessage
from module.common import AIUtils as AIUtils
from pathlib import Path

def daily_task_analyse(img_path:list):
    """

    :param img_path: 要分析的图片路径
    :return:
    """

    image_base64 = AIUtils.get_base64(img_path[0])
    #加载每日实训任务列表

    json_path = Path(__file__).resolve().parent.parent.parent.joinpath("assets","json")
    #加载返回数据格式
    return_format = json_load(json_path.joinpath("power_format.json"))


    # 构建提示词
    messages = [
        SystemMessage(content="你是一个专业的图像分析师"),

        HumanMessage(
            content=[

                {"type": "text", "text": f"根据下面给定的图片,识别出后备开拓力数值和剩余的开拓力数值，仅返回最终的识别结果，要求返回格式{return_format}"},
                {
                    "type": "image",
                    "image": f"data:image/png;base64,{image_base64}"
                }

            ]
        )]
    #获取ai返回结果
    content = AIUtils.get_ai_messages(messages)
    return json_to_list(content)

#根据路径加载json格式文档
def json_load(file_path:str):

    # print(file_path)
    json_loader = JSONLoader(
        file_path=file_path,
        jq_schema=".",
        text_content=False,
    )
    documents = json_loader.load()
    page_content = documents[0].page_content
    return page_content

#将ai返回结果解析为list数组
def json_to_list(s):
    try:
        result = ast.literal_eval(s)
        return result
    except:
        return None

assets_path = Path(__file__).resolve().parent.parent.parent.joinpath("assets")

if __name__ == '__main__':
    result = daily_task_analyse(img_path=[assets_path.joinpath("images","common","screenshot.png")])
    print(type(result["data"]["current_power"]))


