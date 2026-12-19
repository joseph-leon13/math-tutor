"""FastAPI dependencies: everything comes from `app.state`, built once in the container."""

from typing import Annotated

from fastapi import Depends, Request

from notebook_tutor.core.config import Settings
from notebook_tutor.gateway import Gateway
from notebook_tutor.router import RouterPolicy
from notebook_tutor.runner import CheckRunner


def get_settings_dep(request: Request) -> Settings:
    return request.app.state.settings


def get_policy(request: Request) -> RouterPolicy:
    return request.app.state.policy


def get_check_runner(request: Request) -> CheckRunner:
    return request.app.state.check_runner


def get_gateway(request: Request) -> Gateway:
    return request.app.state.gateway


SettingsDep = Annotated[Settings, Depends(get_settings_dep)]
PolicyDep = Annotated[RouterPolicy, Depends(get_policy)]
CheckRunnerDep = Annotated[CheckRunner, Depends(get_check_runner)]
GatewayDep = Annotated[Gateway, Depends(get_gateway)]
