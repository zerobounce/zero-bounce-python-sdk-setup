from datetime import datetime

from . import ZBValidateStatus, ZBValidateSubStatus
from typing import List

from ._zb_response import ARRAY, FLAG, OBJECT, STRING, ZBResponse, items_as_received
from ._zb_utils import parse_bool, parse_datetime, safe_enum_convert


class ZBDetectedService(ZBResponse):
    """One service or integration detected for a domain."""

    name: str = None
    """Display name, e.g. "Shopify"."""

    key: str = None
    """Stable identifier, e.g. "shopify"."""

    category: str = None
    """Category, e.g. "Developer & Cloud"."""

    _FIELD_TYPES = {"name": STRING, "key": STRING, "category": STRING}


class ZBDomainDetectedServices(ZBResponse):
    """The services and integrations detected for the domain (``domain_info`` with ``await_domain_info``)."""

    integrations: List[ZBDetectedService] = None
    """Detected integrations; None when the API sent null."""

    services: List[ZBDetectedService] = None
    """Detected services; None when the API sent null."""

    _FIELD_TYPES = {"integrations": ARRAY, "services": ARRAY}
    _ITEMS = {"integrations": ZBDetectedService, "services": ZBDetectedService}

    def __init__(self, data):
        super().__init__(data)
        self.integrations = items_as_received(data, "integrations", ZBDetectedService)
        self.services = items_as_received(data, "services", ZBDetectedService)


class ZBValidateResponse(ZBResponse):
    """This is the response for the GET /validate request."""

    address: str = None
    """The email address you are validating."""

    status: ZBValidateStatus = None
    """one of [valid, invalid, catch-all, unknown, spamtrap, abuse, do_not_mail]"""

    sub_status: ZBValidateSubStatus = None
    """one of [antispam_system, greylisted, mail_server_temporary_error, forcible_disconnect,
    mail_server_did_not_respond, timeout_exceeded, failed_smtp_connection, mailbox_quota_exceeded,
    exception_occurred, possible_trap, role_based, global_suppression, mailbox_not_found, no_dns_entries,
    failed_syntax_check, possible_typo, unroutable_ip_address, leading_period_removed, does_not_accept_mail,
    alias_address, role_based_catch_all, disposable, toxic, alternate, mx_forward, blocked, allowed, accept_all,
    role_based_accept_all, gold, ai_agent_mailbox]"""

    account: str = None
    """The portion of the email address before the "@" symbol."""

    domain: str = None
    """The portion of the email address after the "@" symbol."""

    did_you_mean: str = None
    """Suggestive Fix for an email typo"""

    domain_age_days: str = None
    """Age of the email domain in days or [null]."""

    active_in_days: str = None
    """Last activity bucket when activity_data was requested (e.g. 30, 365+)."""

    active_first_seen: str = None
    """First date activity was detected (YYYY-MM-DD)."""

    free_email: bool = False
    """[true/false] If the email comes from a free provider."""

    mx_found: bool = False
    """[true/false] Does the domain have an MX record."""

    mx_record: str = None
    """ The preferred MX record of the domain"""

    smtp_provider: str = None
    """The SMTP Provider of the email or [null] [BETA]."""

    catchall_domain: bool = None
    """[true/false or null] Is the domain name a catch-all (the domain email server responds with valid to any SMTP checks and emailing to an invalid might not bounce)?"""

    firstname: str = None
    """The first name of the owner of the email when available or [null]."""

    lastname: str = None
    """The last name of the owner of the email when available or [null]."""

    gender: str = None
    """The gender of the owner of the email when available or [null]."""

    city: str = None
    """The city of the IP passed in or [null]"""

    region: str = None
    """The region/state of the IP passed in or [null]"""

    zipcode: str = None
    """The zipcode of the IP passed in or [null]"""

    country: str = None
    """The country of the IP passed in or [null]"""

    processed_at: datetime = None
    """The UTC time the email was validated."""

    domain_website_exists: str = None
    """With domain_info: whether the domain has a website ("true", "false" or "unchecked")."""

    domain_registrant_company_name: str = None
    """With domain_info: the WHOIS registrant company, "not_found" or "unchecked"."""

    domain_detected_services: ZBDomainDetectedServices = None
    """With domain_info: the services and integrations detected for the domain; None when the API did not send
    it or sent null."""

    message: str = None
    """Set instead of a result while greylist processing is still running; call validate again later."""

    raw_status: str = None
    """``status`` exactly as the API sent it, kept when it is a value this SDK version does not know
    (``status`` is then None)."""

    raw_sub_status: str = None
    """``sub_status`` exactly as the API sent it, kept when it is a value this SDK version does not know
    (``sub_status`` is then None)."""

    _FIELD_TYPES = {
        "address": STRING, "status": STRING, "sub_status": STRING, "account": STRING, "domain": STRING,
        "did_you_mean": STRING, "domain_age_days": STRING, "active_in_days": STRING, "active_first_seen": STRING,
        "free_email": FLAG, "mx_found": FLAG, "mx_record": STRING, "smtp_provider": STRING,
        "catchall_domain": FLAG, "firstname": STRING, "lastname": STRING, "gender": STRING, "city": STRING,
        "region": STRING, "zipcode": STRING, "country": STRING, "processed_at": STRING,
        "domain_website_exists": STRING, "domain_registrant_company_name": STRING, "domain_detected_services": OBJECT,
        "message": STRING,
        "Message": STRING,
    }
    _OBJECTS = {"domain_detected_services": ZBDomainDetectedServices}
    _SDK_FIELDS = ("raw_status", "raw_sub_status")

    @classmethod
    def _required_fields(cls, data):
        # The greylist answer {"Message": "..."} is a result without an address or a status.
        if "address" not in data and "status" not in data and (
            isinstance(data.get("Message"), str) or isinstance(data.get("message"), str)
        ):
            return ()
        return ("address", "status")

    def __init__(self, data):
        super().__init__(data)
        if self.message is None and isinstance(self.__dict__.get("Message"), str):
            self.message = self.__dict__["Message"]
        detected = self.__dict__.get("domain_detected_services")
        self.domain_detected_services = None if detected is None else ZBDomainDetectedServices(detected)
        self.raw_status = self.status
        self.raw_sub_status = self.sub_status
        self.status = safe_enum_convert(ZBValidateStatus, self.status, "status")
        self.sub_status = safe_enum_convert(ZBValidateSubStatus, self.sub_status, "sub_status")
        for flag in ("free_email", "mx_found", "catchall_domain"):
            if flag in self.__dict__:
                setattr(self, flag, parse_bool(self.__dict__[flag]))
        self.processed_at = parse_datetime(
            self.processed_at, ("%Y-%m-%d %H:%M:%S.%f", "%Y-%m-%d %H:%M:%S"), "processed_at"
        )
