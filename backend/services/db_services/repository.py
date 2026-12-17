from sqlalchemy.orm import Session, joinedload
from models import models
from services.encryption_service.encryption import crypto_service


class DBRepository:
    @staticmethod
    def issue_certificates_for_event(
        db: Session,
        event_id: int,
        issued_items: list[dict],
    ):
        """
        Обновляет статусы и certificate_url у заявок и всех принятых участников команды.
        issued_items: [{"reg_id": 1, "status": "winner", "result_detail": "1 место", "certificate_url": "/certificates/..."}]
        """
        updated_regs = []
        for item in issued_items:
            reg = (
                db.query(models.Registration)
                .options(joinedload(models.Registration.members))
                .filter(
                    models.Registration.id == item["reg_id"],
                    models.Registration.event_id == event_id,
                )
                .first()
            )
            if not reg:
                continue

            reg.status = item["status"]
            reg.result_detail = item["result_detail"]
            reg.progress_percent = 100
            reg.certificate_url = item["certificate_url"]

            member_certs = item.get("member_certs", {})
            for member in reg.members:
                if member.user_id != reg.user_id:
                    member_cert_url = member_certs.get(member.user_id, item["certificate_url"])
                    existing_member_reg = (
                        db.query(models.Registration)
                        .filter(
                            models.Registration.user_id == member.user_id,
                            models.Registration.event_id == event_id,
                        )
                        .first()
                    )
                    if existing_member_reg:
                        existing_member_reg.status = item["status"]
                        existing_member_reg.result_detail = item["result_detail"]
                        existing_member_reg.progress_percent = 100
                        existing_member_reg.certificate_url = member_cert_url
                    else:
                        db.add(
                            models.Registration(
                                user_id=member.user_id,
                                event_id=event_id,
                                team_name=reg.team_name,
                                status=item["status"],
                                result_detail=item["result_detail"],
                                progress_percent=100,
                                certificate_url=member_cert_url,
                            )
                        )
            updated_regs.append(reg)

        db.commit()
        return updated_regs

    @staticmethod
    def get_all_users(db: Session):
        return db.query(models.User).all()

    @staticmethod
    def get_user_by_id(db: Session, user_id: int):
        return db.query(models.User).filter(models.User.id == user_id).first()

    @staticmethod
    def get_templates(db: Session, template_type: str = None):
        query = db.query(models.EventTemplate)
        if template_type:
            query = query.filter(models.EventTemplate.template_type == template_type)
        return query.all()

    @staticmethod
    def create_template(db: Session, template_data: dict):
        new_tpl = models.EventTemplate(**template_data)
        db.add(new_tpl)
        db.commit()
        db.refresh(new_tpl)
        return new_tpl


    @staticmethod
    def get_all_events(db: Session, category: str = None, source_type: str = None, user_group: str = None, include_drats = False):
        query = db.query(models.Event)
        if category:
            query = query.filter(models.Event.category == category)
        if source_type:
            query = query.filter(models.Event.source_type == source_type)
            
        events = query.all()
        
        if user_group:
            group_prefix = user_group.split("-")[0].upper()
            events = [
                e for e in events
                if not e.target_groups 
                or "ALL" in e.target_groups 
                or group_prefix in [g.upper() for g in e.target_groups]
            ]

        if not(include_drats):
            events = [event for event in events if event.status == "published"]
            
        return events


    @staticmethod
    def get_event_by_id(db: Session, event_id: int):
        return db.query(models.Event).filter(models.Event.id == event_id).first()

    @staticmethod
    def create_event(db: Session, event_data: dict):
        new_event = models.Event(**event_data)
        db.add(new_event)
        db.commit()
        db.refresh(new_event)
        return new_event

    @staticmethod
    def get_user_registrations(db: Session, user_id: int):
        return (
            db.query(models.Registration)
            .options(
                joinedload(models.Registration.event),
                joinedload(models.Registration.members).joinedload(models.TeamMember.user)
            )
            .filter(models.Registration.user_id == user_id)
            .all()
        )

    @staticmethod
    def get_event_participants(db: Session, event_id: int):
        regs = (
            db.query(models.Registration)
            .options(
                joinedload(models.Registration.user),
                joinedload(models.Registration.members).joinedload(models.TeamMember.user)
            )
            .filter(models.Registration.event_id == event_id)
            .all()
        )
        for reg in regs:
            db.expunge(reg)
            reg.phone = crypto_service.decrypt(reg.phone)
            reg.email = crypto_service.decrypt(reg.email)
        return regs

    @staticmethod
    def create_registration(
        db: Session,
        user_id: int,
        event_id: int,
        team_name: str = None,
        phone: str = None,
        email: str = None,
        invited_user_ids: list[int] = None,
        external_team_info: str = None,
        submissions_json: dict = None
    ):
        phone=crypto_service.encrypt(phone),
        email=crypto_service.encrypt(email),
        existing = (
            db.query(models.Registration)
            .filter(
                models.Registration.user_id == user_id,
                models.Registration.event_id == event_id
            )
            .first()
        )
        if existing:
            return existing
        reg = models.Registration(
            user_id=user_id,
            event_id=event_id,
            team_name=team_name,
            phone=phone,
            email=email,
            external_team_info=external_team_info,
            submissions_json=submissions_json or {},
            status="registered",
            result_detail="Заявка подана",
            progress_percent=25
        )
        db.add(reg)
        db.flush()

        if invited_user_ids is not None:
            db.add(models.TeamMember(
                registration_id=reg.id,
                user_id=user_id,
                is_captain=True,
                invite_status="accepted"
            ))
            for member_id in invited_user_ids:
                if member_id != user_id:
                    db.add(models.TeamMember(
                        registration_id=reg.id,
                        user_id=member_id,
                        is_captain=False,
                        invite_status="invited"
                    ))

        db.commit()
        db.refresh(reg)
        return reg

    @staticmethod
    def update_registration_submissions(db: Session, reg_id: int, new_submissions: dict):
        reg = db.query(models.Registration).filter(models.Registration.id == reg_id).first()
        if reg:
            current_data = dict(reg.submissions_json) if reg.submissions_json else {}
            current_data.update(new_submissions)
            reg.submissions_json = current_data
            db.commit()
            db.refresh(reg)
        return reg

    @staticmethod
    def update_registration_stage(
        db: Session, 
        reg_id: int, 
        status: str, 
        result_detail: str, 
        progress_percent: int, 
        certificate_url: str = None
    ):
        reg = db.query(models.Registration).filter(models.Registration.id == reg_id).first()
        if reg:
            reg.status = status
            reg.result_detail = result_detail
            reg.progress_percent = progress_percent
            if certificate_url:
                reg.certificate_url = certificate_url
            db.commit()
            db.refresh(reg)
        return reg

    @staticmethod
    def get_user_invites(db: Session, user_id: int):
        return (
            db.query(models.TeamMember)
            .options(
                joinedload(models.TeamMember.registration).joinedload(models.Registration.event),
                joinedload(models.TeamMember.registration).joinedload(models.Registration.user)
            )
            .filter(
                models.TeamMember.user_id == user_id,
                models.TeamMember.invite_status == "invited"
            )
            .all()
        )

    @staticmethod
    def respond_to_invite(db: Session, invite_id: int, accept: bool):
        invite = db.query(models.TeamMember).filter(models.TeamMember.id == invite_id).first()
        if invite:
            invite.invite_status = "accepted" if accept else "declined"
            db.commit()
            db.refresh(invite)
        return invite

    # --- БАННЕРЫ ---
    @staticmethod
    def get_active_banners(db: Session, user_id: int, user_group: str = None):
        dismissed_ids = [
            d.event_id
            for d in db.query(models.DismissedBanner)
            .filter(models.DismissedBanner.user_id == user_id)
            .all()
        ]
        query = db.query(models.Event).filter(
            models.Event.is_banner == True,
            models.Event.status == "published"
        )
        if dismissed_ids:
            query = query.filter(~models.Event.id.in_(dismissed_ids))

        banners = query.all()
        if user_group:
            group_prefix = user_group.split("-")[0].upper()
            banners = [
                b for b in banners
                if not b.target_groups
                or "ALL" in b.target_groups
                or group_prefix in [g.upper() for g in b.target_groups]
            ]
        return banners


    @staticmethod
    def update_event(db: Session, event_id: int, update_data: dict):
        ev = db.query(models.Event).filter(models.Event.id == event_id).first()
        if not ev:
            return None
        for key, value in update_data.items():
            if hasattr(ev, key) and value is not None:
                setattr(ev, key, value)
        db.commit()
        db.refresh(ev)
        return ev

    @staticmethod
    def dismiss_banner(db: Session, user_id: int, event_id: int):
        exists = (
            db.query(models.DismissedBanner)
            .filter(
                models.DismissedBanner.user_id == user_id,
                models.DismissedBanner.event_id == event_id
            )
            .first()
        )
        if not exists:
            db.add(models.DismissedBanner(user_id=user_id, event_id=event_id))
            db.commit()
