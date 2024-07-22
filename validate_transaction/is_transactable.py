from django.conf import settings


CONFIGURATIONS = {
    "process_name": "TRANSFER",
    "process_type": "INTEREST_OF_LAND",
    "property_status": "ACTIVE",
    "enumeration_status": "ENUMERATED",
    "validation_status": "VALIDATED",
    "property_in_registration": True,
    "property_has_register": True,
    "register_nature_of_title": "ALLOW_ANY",
    "register_status": "ACTIVE",
    "ownership_holding_type": ["ALLOW_ANY"],
    "ownership_proprietor_rights": "PROPRIETOR",
    "inhibiting_encumbrances": ["CHARGE", "LONG_TERM_LEASE", "SHORT_TERM_LEASE"],
    "inhibiting_inhibitions": ["CAUTION", "INHIBITION_ORDER", "INHIBITION-ORDER", "RESTRICTION", "CAVEAT"],
    "required_encumbrances": [],  # processes such as Long term lease with undertaking will require
    "required_inihibitions": [],  # processes such as Removal of caution will require the caution inhibtion
    "allowed_ongoing_processes": ["ENUMERATION", "INHIBITION-ORDER", "SEARCH", "RESTRICTION", "CAUTION", "PRINT TITLE LEASE CERTIFICATE", "COURT-ORDER", "POWER-OF-ATTORNEY", "PRINT IR TITLE LEASE CERTIFICATE", "LRA_66_INHIBITION_ORDER", "STAMP-DUTY"],  # processes that can be done on a parcel with ongoing processes

    "parcel_in_survey": True,
    "survey_status": "ACTIVE",
    "survey_validation_status": "VALIDATED",
    "validate_invoices": True
}

class UsefulFunctionsClass:
    
    def __init__(self) -> None:
        pass
    
    """Response formatter"""
    def _(self, func_):
        is_fine, info = func_()
        if not is_fine:
            raise ValueError(info)
        return is_fine, info
    
    """Return readable text"""
    def _r(self, obj):
        if isinstance(obj, str):
            return obj.replace("_"," ").replace("-", " ").title()
        if isinstance(obj, list):
            # recur through list
            text = [self._r(el) for el in obj]
            return ", ".join(text)
        try:
            return self._r(str(obj))
        except:
            return '**'
        

class ValidateTransactableParcel(UsefulFunctionsClass):
    def __init__(self, parcel_number, context, configurations=CONFIGURATIONS, **kwargs):
        self.active_ownership = None
        self.property_router: dict = None
        self.property_instance: dict = None
        self.parcel_number = parcel_number.upper().replace(" ", "")
        self.configs = configurations
        self.nature_of_title = kwargs.get("nature_of_title") or None
        self.context = context
        self.property_reg_details = {}
        self.readable_nature_of_title = ""

    def false_res(self, msg):
        return False, f"{msg}"

    def true_res(self, msg):
        return True, {
            "details": msg,
            "parcel_number": self.parcel_number,
            "nature_of_title": self.nature_of_title,
            "property_instance": self.property_instance,
            "property_router": self.property_router,
            "ownership_instance": self.active_ownership
        }
    

    def parcel_is_transactable(self, validate=True):
        """Call this method. Raise error if anything happens"""
        try:
            if validate:
                self._(self.check_inhibiting_ongoing_processes)

            if self.configs['property_in_registration']:
                self._(self.get_property_instance_instance_as_dict)
                
                if validate:
                    self._(self.validate_land_reg_property)
                    
                    if self.nature_of_title == "LEASEHOLD":
                        self._(self.validate_land_admin_status)
                        
            if validate:
                if self.configs['parcel_in_survey']:
                    self._(self.validate_survey_parcel_status)
                
            # process not allowed if invoices not settled
            if settings.SECRET_KEY != "secret" and validate:
                if self.configs['validate_invoices']:
                    self._(self.parcel_no_pending_invoices)
        except ValueError as e:
            return self.false_res(e)

        return self.true_res("Parcel can be used for transaction")

    
    def get_property_instance_instance_as_dict(self):
        success, info = registration_property_details(property_number=self.parcel_number, headers=self.context['headers'])
        if not success:
            return self.false_res(info['details'])
        else:
            self.property_reg_details = info['details']
            if self.property_reg_details['property_status'] != "ACTIVE":
                return self.false_res('Property is not active')
            if self.property_reg_details['validation_status'] != "VALIDATED":
                return self.false_res('Property is not valid')

            """change object of the received data to fit object"""
            success, info = self.recalibrate_property_instance_to_return_active_useful_entries()
            if not success:
                return self.false_res(info)
        return True, "Very fine"

    
    def get_transactable_register(self):
        allowed_nature_of_title_in_order_of_preference = ["LONG_TERM_LEASE", "SECTIONAL_PROPERTY", "LEASEHOLD", "FREEHOLD"]

        """the lambda below returns the register with min index of nature of title as above. only active registers"""
        """soon, add a filter if term is past today since 'lease_from'"""
        try:
            self.property_router = min((entry for entry in self.property_reg_details.get('register', []) if entry['property_status'] == "ACTIVE"), key=lambda x: allowed_nature_of_title_in_order_of_preference.index(x['nature_of_title']))
        except: 
            return self.false_res('This property has no transactable register.')
        """return void"""
        return self.true_res('Very fine')


    def recalibrate_property_instance_to_return_active_useful_entries(self):
        self.property_instance = self.property_reg_details
        if bool(self.property_reg_details.get('register', [])):

            """choose the first of register if nature of title provided or in the required order"""
            success, info = self.get_transactable_register()
            if not success:
                return self.false_res(info)
            self.nature_of_title = self.property_router['nature_of_title']
            self.readable_nature_of_title = self._r(self.property_router['nature_of_title'])
            
            if self.nature_of_title == "LONG_TERM_LEASE":
                self.configs['parcel_in_survey'] = False

        """set property instance dict"""
        self.property_instance = self.property_reg_details

        return True, 'Done'

    
    def validate_land_reg_property(self):
        """ENUMERATION STATUS"""
        if self.property_instance['enumeration_status'] != self.configs['enumeration_status'] and self.configs['enumeration_status'] != "ALLOW_ANY":
                return self.false_res(f"There is a problem with ownership status for {self.parcel_number} ({self.readable_nature_of_title}).")
        
        """PROPERTY STATUS OF PROPERTY INSTANCE"""
        if self.property_instance['property_status'] != self.configs['property_status']:
            return self.false_res(f"Parcel number {self.parcel_number} ({self.readable_nature_of_title}) is {self.property_instance['property_status']}.")
        
        """VALIDATION STATUS - the  nature of data posted, if no errors"""
        if self.property_instance['validation_status'] != self.configs['validation_status']:
            return self.false_res(f"Parcel number {self.parcel_number} ({self.readable_nature_of_title}) is {self.property_instance['validation_status']}")
        
        """Property register"""
        if self.configs['property_has_register']:
            """Property must have an active register"""
            if not self.property_router:
                return self.false_res(f"Property number {self.parcel_number} ({self.readable_nature_of_title}) does not have any register")
            
            """Check nature of title"""
            if self.configs['register_nature_of_title'] != "ALLOW_ANY":
                if self.property_router['nature_of_title'] != self.configs['register_nature_of_title']:
                    return self.false_res(f"A {self.readable_nature_of_title} register is required for this transaction.")
            
            """Inhibtioins, court orders, caveats"""
            inhibitions = [prop for prop in self.property_router['proprietorship_section'] if prop['inhibition'] in self.configs['inhibiting_inhibitions'] and prop['status'] == "ACTIVE"]
            if bool(inhibitions):
                return self.false_res(f"{self.parcel_number} ({self.readable_nature_of_title}) has an active {self._r(inhibitions[0]['inhibition'])} preventing this transaction")
            
            """Encumbrances, eg charge, long term lease"""
            if bool([prop for prop in self.property_router['encumbrance_section'] if prop['nature_of_encumbrance'] in self.configs['inhibiting_encumbrances'] and prop['status'] == "ACTIVE"]):
                return self.false_res(f"{self.parcel_number} ({self.readable_nature_of_title}) has an active encumbrance preventing this transaction")
            
            """required encumbrances"""
            if bool(self.configs['required_encumbrances']):
                if not bool([prop for prop in self.property_router['encumbrance_section'] if prop['nature_of_encumbrance'] in self.configs['required_encumbrances']]):
                    return self.false_res(f"{self.parcel_number} ({self.readable_nature_of_title}) should have an active {self._r(self.configs['required_encumbrances'][0])} encumbrance")
                
            
            """Active ownership ? """
            active_ownership = [ownership for ownership in self.property_router['ownership'] if ownership['active']]
            if not bool(active_ownership):
                return self.false_res(f"{self.parcel_number} ({self.readable_nature_of_title}) does not have an active ownership")
            if len(active_ownership) > 1:
                return self.false_res(f"{self.parcel_number} ({self.readable_nature_of_title}) has conflicting ownership data.")
            self.active_ownership = active_ownership[0]
            if "ALLOW_ANY" not in self.configs['ownership_holding_type']:
                if self.active_ownership['holding_type'] not in self.configs['ownership_holding_type']:
                    return self.false_res(f"Invalid ownership type for {self.parcel_number} ({self.readable_nature_of_title}) for this process.")
       
        """Return Gibberish"""
        return True, "Fine"
    
    def validate_survey_parcel_status(self):
        """Survey data to be valdiated from survey department"""
        survey_details_ = survey_details(
            parcel_number=self.parcel_number,
            headers=self.context['headers']
        )
        if not survey_details_:
            return self.false_res(f'Survey information for {self.parcel_number} is not currently available')
        # validate survey status
        if survey_details_['property_status'] != self.configs['survey_status']:
            return self.false_res(f'Survey parcel number {self.parcel_number} is not active')
        # validate survey validation status
        if survey_details_['validation_status'] != self.configs['survey_validation_status']:
            return self.false_res(f'Survey parcel data for parcel number {self.parcel_number} is not valid')
        
        return True, "Fine"
    
    def validate_land_admin_status(self):
        if self.nature_of_title in ['LEASEHOLD'] and not self.property_instance['county_parcel']:
                # validate land admin status
            land_admin_response = get_land_admin_status(
                parcels=[self.parcel_number],
                headers=self.context['headers']
            )
            if land_admin_response:
                # validate land admin status
                if not (land_admin_response[0]['exists'] and land_admin_response[0]['valid']):
                    return self.false_res('Property lease details are not valid.')
            else:
                return self.false_res("Cannot verify lease details for property")
        return True, "Fine"
    
    def parcel_no_pending_invoices(self):
        parcel_pending_invoices = get_parcel_invoices_status(
            parcel_number=self.parcel_number,
            multiple_status=['PENDING', 'PARTIAL'],
            page_size=1,
            headers=self.context['headers']
        )
        if parcel_pending_invoices:
            non_search_invoices = [invoice for invoice in parcel_pending_invoices['results'] if invoice['fee_schedule'] != "DLR_0040_1000"]
            if bool(non_search_invoices):
                return self.false_res(f'Parcel has {len(non_search_invoices)} pending system invoices. Cannot proceed.')
        return True, "Done"

    def check_inhibiting_ongoing_processes(self):
        if settings.SECRET_KEY != "secret":
            current_processes = RegistrationServicesLinkages.objects.filter(
                Q(parcel_number=self.parcel_number) | 
                Q(linkage_parcel_numbers__parcel_number=self.parcel_number),
                application_status='ONGOING'
            ).exclude(process_name__in=self.configs['allowed_ongoing_processes'])
            if current_processes.exists():
                processes = list(current_processes.all().values_list('process_name', flat=True))
                return self.false_res(f"There are ongoing process for this parcel: {self._r(list(set(processes[0:2])))}. Please await their completion.")
        return True, "Fine"

