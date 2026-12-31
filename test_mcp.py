import asyncio,sys,os
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
async def test():
    p=StdioServerParameters(command=sys.executable,args=['server.py'],env=dict(os.environ,MEMORY_DB='sample.sqlite',HF_HUB_OFFLINE='1'))
    async with stdio_client(p) as (r,w), ClientSession(r,w) as s:
        await s.initialize()
        print([x.name for x in (await s.list_tools()).tools])
        for name,args,expected in [('sync_status',{},'Gemini'),('search_conversations',dict(query='蛋糕'),'Gemini'),('get_conversation',dict(cid='abc'),'高血压'),('semantic_search',dict(query='心血管疾病',limit=1),'ChatGPT')]:
            out=await s.call_tool(name,args)
            print(out.content)
            assert not out.isError and expected in str(out.content)
asyncio.run(test())
