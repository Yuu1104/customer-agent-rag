from fastapi import APIRouter
 
from app.agents.router_agent import route_question
from app.schemas.route_schema import RouteRequest, RouteResponse
 
 
router = APIRouter(prefix="/api", tags=["route"])
 
 
@router.post("/route", response_model=RouteResponse)
def route_api(request: RouteRequest) -> RouteResponse:
    """Router Agent 调试接口。
 
    作用：
    输入一个用户问题，返回语言、产品、问题类型等路由结果。
    这个接口不做检索，也不调用 LLM。
    """
    route = route_question(request.question)
 
    return RouteResponse(
        question=request.question,
        route=route,
    )
