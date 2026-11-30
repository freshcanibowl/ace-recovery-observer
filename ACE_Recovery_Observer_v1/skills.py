"""Deterministic synthetic skill gateway; no external actions or clinical inference."""
from temporal import Observation, instant, digest
from dataclasses import dataclass
from copy import deepcopy

@dataclass(frozen=True)
class Task:
    id: str
    tenant: str
    patient: str
    kind: str
    due: str

MESSAGES={'en':'Please review the fictional care task with your caregiver.', 'ms':'Sila semak tugasan penjagaan rekaan bersama penjaga anda.', 'zh':'请与照护者核对虚构护理任务。'}
class Gateway:
    def __init__(self,memory,tasks=()):
        self.memory=memory; self.tasks={t.id:t for t in tasks}; self.audit=[]
    def call(self,token,tenant,patient,now,skill,args,synthetic=False):
        result={'status':'DENY'}
        try:
            if synthetic is not True or type(args) is not dict: raise ValueError()
            self.memory.authorize(token,tenant,patient,now)
            if skill=='consent':
                if args: raise ValueError()
                data={'scope':'synthetic_only'}
            elif skill=='observe':
                o=Observation(**args)
                if (o.tenant,o.patient)!=(tenant,patient): raise ValueError()
                self.memory.add(token,o,now); data={'observation_id':o.id}
            elif skill in ('recall','explain'):
                if set(args)!={'subject'}: raise ValueError()
                s=self.memory.snapshot(token,tenant,patient,now,args['subject'])
                if s['status']!='ALLOW_SYNTHETIC_ONLY': raise ValueError()
                data=s if skill=='recall' else {'evidence':s['payload']['evidence'],'context_digest':s['digest']}
            elif skill in ('reminder','handoff','language'):
                expected={'task_id','language'} if skill=='language' else {'task_id'}
                if set(args)!=expected: raise ValueError()
                t=self.tasks[args['task_id']]
                if (t.tenant,t.patient)!=(tenant,patient) or t.kind!='fixture_checkin': raise ValueError()
                data={'task_id':t.id,'due':instant(t.due).isoformat(),'delivery':'NOT_SENT'}
                if skill=='language': data['message']=MESSAGES[args['language']]
                if skill=='handoff': data['state']='PENDING_HUMAN_REVIEW'
            elif skill=='escalate':
                if set(args)!={'event'} or args['event'] not in ('fixture_help_requested','fixture_task_unacknowledged'): raise ValueError()
                data={'state':'PENDING_HUMAN_REVIEW','delivery':'NOT_SENT'}
            else: raise ValueError()
            result={'status':'ALLOW_SYNTHETIC_ONLY','data':data}
        except (ValueError,TypeError,KeyError,AttributeError,PermissionError,OverflowError): pass
        self.audit.append({'sequence':len(self.audit)+1,'skill':skill if skill in ('consent','observe','recall','explain','reminder','handoff','language','escalate') else 'unknown','status':result['status']})
        return deepcopy(result)
