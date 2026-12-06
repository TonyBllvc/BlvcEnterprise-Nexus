from celery import Celery
from nexus.core.config import get_settings

settings=get_settings()
celery_app=Celery("blvcenterprise_nexus",broker=settings.redis_url,backend="rpc://")
celery_app.conf.update(task_default_queue="nexus-maintenance",task_track_started=True,task_acks_late=True,worker_prefetch_multiplier=1)

@celery_app.task(name="nexus.infrastructure.celery.smoke")
def smoke_task(value:str="ready")->dict[str,str]:
    return {"status":"ok","value":value}
