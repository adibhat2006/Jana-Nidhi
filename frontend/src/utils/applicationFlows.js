/**
 * Scheme-specific application guidelines, portal flows, and drill-down application form sub-steps.
 * Schemes without a custom entry receive a level-aware default guide.
 */

const CUSTOM_FLOWS = {
  KA_SSP_POSTMATRIC: {
    steps: [
      {
        stepNumber: 1,
        type: 'start',
        title: 'Check Eligibility & Gather Documents',
        description:
          'Keep your Aadhaar, Income & Caste Certificate RD numbers (issued via Nadakacheri), SSLC/PUC marks card, and Aadhaar-seeded bank passbook ready.',
        docs: ['Aadhaar Card', 'Income & Caste RD Number', 'SSLC/PUC Marks Card', 'Bank Passbook'],
      },
      {
        stepNumber: 2,
        type: 'action',
        title: 'Register on SSP Portal & Complete e-KYC',
        description:
          'Visit ssp.postmatric.karnataka.gov.in, create your student account using your Aadhaar number, and verify via Aadhaar OTP e-KYC.',
      },
      {
        stepNumber: 3,
        type: 'action',
        hasSubFlow: true,
        title: 'Fill Post-Matric Application Form',
        description:
          'Log in and complete each SSP form section—identity/RD numbers, study & institution details, hostel/fee details, and bank seeding check.',
        docs: ['Bonafide / Admission Proof', 'Fee Receipt'],
      },
      {
        stepNumber: 4,
        type: 'verify',
        title: 'Institute & Department Verification',
        description:
          'Your College Nodal Officer verifies your enrollment and attendance, followed by scrutiny by the concerned welfare department (SC/ST/OBC/Minority).',
      },
      {
        stepNumber: 5,
        type: 'end',
        title: 'DBT Scholarship Disbursed',
        description:
          'After final sanction, the scholarship amount is transferred directly to your Aadhaar-seeded bank account via DBT.',
      },
    ],
    applicationSubSteps: [
      {
        title: 'Section 1: Personal & Identity Details',
        fieldsAsked: [
          'Student Full Name (as per Aadhaar)',
          'Aadhaar Number & Consent for e-KYC',
          'Date of Birth & Gender',
          'Parent / Guardian Name & Active Mobile Number',
        ],
        tip: 'Match your name and date of birth exactly with your Aadhaar card and SSLC marks card.',
      },
      {
        title: 'Section 2: Caste, Income & RD Numbers',
        fieldsAsked: [
          'Social Category (SC / ST / OBC / Minority)',
          'Caste Certificate RD Number (Nadakacheri)',
          'Income Certificate RD Number & Annual Family Income',
          'Disability / Minority Status (if applicable)',
        ],
        tip: 'Ensure your RD certificate is valid and linked to your name before entering it—SSP auto-fetches data from Nadakacheri.',
      },
      {
        title: 'Section 3: Study & Institution Details',
        fieldsAsked: [
          'College Name & AISHE / College Code',
          'Course, Discipline & Year / Semester',
          'University Registration / SATS Number',
          'Admission Type (Government / Aided / Private Management)',
        ],
        tip: 'Double-check your College Code and course year with your college scholarship nodal officer.',
      },
      {
        title: 'Section 4: Hostel, Fee & e-Attestation',
        fieldsAsked: [
          'Hostel Status (Day Scholar / Govt Hostel / Private Hostel)',
          'Tuition & Examination Fee Paid (from Fee Receipt)',
          'e-Attestation Document IDs (if studying outside/private)',
        ],
        tip: 'Keep a clear PDF/photo of the current year’s fee receipt with receipt number and date visible.',
      },
      {
        title: 'Section 5: Bank & Aadhaar Seeding Check',
        fieldsAsked: [
          'Aadhaar-Seeded Bank Account Confirmation (NPCI Mapper)',
          'Bank Name & Branch Details',
          'Final Declaration & Application Preview',
        ],
        tip: 'SSP pays via DBT to your NPCI Aadhaar-seeded account—verify seeding status with your bank if needed.',
      },
    ],
  },
  KA_VIDYASIRI: {
    steps: [
      {
        stepNumber: 1,
        type: 'start',
        title: 'Prepare Certificates & Marks Cards',
        description:
          'Collect your Aadhaar, Caste & Income RD numbers, SSLC/previous exam marks card, and residential address proof.',
        docs: [
          'Aadhaar Card',
          'Caste & Income RD Number',
          'Previous Marks Card',
          'Residence Proof',
        ],
      },
      {
        stepNumber: 2,
        type: 'action',
        title: 'Create / Log In on SSP / BCWD Portal',
        description:
          'Sign in at ssp.postmatric.karnataka.gov.in using your Aadhaar-linked account and select Vidyasiri food & accommodation assistance.',
      },
      {
        stepNumber: 3,
        type: 'action',
        hasSubFlow: true,
        title: 'Fill Vidyasiri Application Form',
        description:
          'Enter personal, academic, distance-from-college, hostel non-availability, and bank account details across the SSP sections.',
        docs: ['College Admission Proof', 'Bank Passbook'],
      },
      {
        stepNumber: 4,
        type: 'verify',
        title: 'College & Taluk Officer Verification',
        description:
          'Your college and the Backward Classes Welfare Department (Taluk/District Officer) verify merit, income, and hostel status.',
      },
      {
        stepNumber: 5,
        type: 'end',
        title: 'Monthly Assistance Credited via DBT',
        description:
          'Selected students receive monthly food and accommodation assistance directly into their Aadhaar-seeded bank account.',
      },
    ],
    applicationSubSteps: [
      {
        title: 'Section 1: Personal & Residence Details',
        fieldsAsked: [
          'Student Name (as per Aadhaar) & Mobile Number',
          'Permanent Home Address & Taluk / District',
          'Distance Between Home and College (in km)',
        ],
        tip: 'Confirm your home address matches your domicile/ration/Aadhaar record since distance eligibility may be checked.',
      },
      {
        title: 'Section 2: Category & Income RD Verification',
        fieldsAsked: [
          'Caste Category (OBC / Cat-1 / 2A / 3A / 3B / SC / ST)',
          'Caste Certificate RD Number',
          'Income Certificate RD Number',
        ],
        tip: 'Keep the latest income certificate issued within the allowed validity period.',
      },
      {
        title: 'Section 3: Academic & Hostel Non-Availability',
        fieldsAsked: [
          'Previous Exam Percentage / Marks Card Number',
          'Current College, Course & Semester',
          'Confirmation That Govt Hostel Seat Was Not Allotted',
        ],
        tip: 'Students staying in a government hostel are not eligible for Vidyasiri food/accommodation stipend.',
      },
      {
        title: 'Section 4: Bank & Final Submission',
        fieldsAsked: [
          'Aadhaar-Seeded Bank Account Confirmation',
          'Preview & Acknowledgement Download',
        ],
        tip: 'Download and print the final acknowledgement copy to submit to your college nodal officer if requested.',
      },
    ],
  },
  IN_NSP_CSS: {
    steps: [
      {
        stepNumber: 1,
        type: 'start',
        title: 'Verify Class 12 Percentile & Documents',
        description:
          'Confirm you are above the 80th percentile in Class 12 board exams and keep Aadhaar, Class 12 marksheet, income certificate, and college proof ready.',
        docs: ['Aadhaar Card', 'Class 12 Marks Card', 'Income Certificate', 'Bonafide Certificate'],
      },
      {
        stepNumber: 2,
        type: 'action',
        title: 'One-Time Registration (OTR) on NSP',
        description:
          'Visit scholarships.gov.in, complete One-Time Registration (OTR) with Aadhaar face/OTP e-KYC, and generate your permanent OTR ID.',
      },
      {
        stepNumber: 3,
        type: 'action',
        hasSubFlow: true,
        title: 'Fill Central Sector Scholarship Form',
        description:
          'Log in with your OTR ID, select Central Sector Scheme of Scholarship (CSSS), and fill academic, personal, and institute details.',
        docs: ['Fee Receipt', 'Bank Passbook'],
      },
      {
        stepNumber: 4,
        type: 'verify',
        title: 'Institute & State Nodal Verification',
        description:
          'Your college nodal officer (L1) and State/Board Nodal Officer (L2) verify your admission, marks, and regular course status.',
      },
      {
        stepNumber: 5,
        type: 'end',
        title: 'Scholarship Disbursed via PFMS / DBT',
        description:
          'Sanctioned scholarship amounts are credited directly through PFMS to your Aadhaar-seeded bank account.',
      },
    ],
    applicationSubSteps: [
      {
        title: 'Section 1: OTR & Personal Details',
        fieldsAsked: [
          'NSP One-Time Registration (OTR) Number',
          'Domicile State & Category',
          'Annual Family Income & Parent Occupation',
        ],
        tip: 'Your OTR ID is valid across academic years—store it safely for renewals.',
      },
      {
        title: 'Section 2: Class 12 Board & Course Details',
        fieldsAsked: [
          '12th Board Name, Passing Year & Roll Number',
          'Percentage / Percentile Confirmation',
          'Present Institute AISHE Code, Course & Year',
        ],
        tip: 'Enter your Class 12 roll number exactly as printed on your board certificate so NSP can verify your board record.',
      },
      {
        title: 'Section 3: Document Upload & Submission',
        fieldsAsked: [
          'Institution Bonafide Certificate',
          'Income Certificate Scan (PDF/JPEG)',
          'Final Lock & Submit Confirmation',
        ],
        tip: 'Once you click Final Submit, you cannot edit fields without requesting withdrawal from your institute.',
      },
    ],
  },
  IN_AICTE_PRAGATI: {
    steps: [
      {
        stepNumber: 1,
        type: 'start',
        title: 'Confirm AICTE-Approved Course & Documents',
        description:
          'Verify your college is AICTE-approved and keep Class 10/12 marks cards, income certificate, admission letter, and Aadhaar ready.',
        docs: ['Aadhaar Card', 'Admission Letter', 'Income Certificate', 'Marks Cards'],
      },
      {
        stepNumber: 2,
        type: 'action',
        title: 'Register OTR on National Scholarship Portal',
        description:
          'Complete One-Time Registration (OTR) on scholarships.gov.in with Aadhaar OTP verification.',
      },
      {
        stepNumber: 3,
        type: 'action',
        hasSubFlow: true,
        title: 'Fill AICTE Pragati Application',
        description:
          'Choose AICTE Pragati Scholarship for Girl Students and fill institute, tuition fee, and family declaration sections.',
      },
      {
        stepNumber: 4,
        type: 'verify',
        title: 'Institute & AICTE Verification',
        description:
          'Your college nodal officer and AICTE verify enrollment, approved intake, and supporting documents.',
      },
      {
        stepNumber: 5,
        type: 'end',
        title: 'Annual Grant Credited via DBT',
        description:
          'Approved scholars receive annual assistance directly in their Aadhaar-seeded bank account.',
      },
    ],
    applicationSubSteps: [
      {
        title: 'Section 1: Personal & Family Declaration',
        fieldsAsked: [
          'Student Name & OTR ID',
          'Annual Family Income (≤ ₹8 lakh)',
          'Family Girl-Child Declaration',
        ],
        tip: 'Maximum two girl children per family are eligible under Pragati.',
      },
      {
        title: 'Section 2: AICTE Institute & Admission',
        fieldsAsked: [
          'AICTE-Approved Institution Code & Course Name',
          'Mode of Admission & Tuition Fee Amount',
          'Current Year (1st Year or Lateral Entry 2nd Year)',
        ],
        tip: 'Upload the official admission allotment letter issued by the state counselling authority.',
      },
    ],
  },
  IN_PM_KISAN: {
    steps: [
      {
        stepNumber: 1,
        type: 'start',
        title: 'Keep Land & Bank Records Ready',
        description:
          'Gather your Aadhaar card, latest landholding record (RTC / Pahani / Khatauni), and Aadhaar-seeded bank passbook.',
        docs: ['Aadhaar Card', 'Land Record (RTC / Pahani)', 'Bank Passbook'],
      },
      {
        stepNumber: 2,
        type: 'action',
        title: 'New Farmer Registration & e-KYC',
        description:
          'Visit pmkisan.gov.in (or your nearest CSC / Raitha Samparka Kendra) and complete OTP-based or biometric e-KYC.',
      },
      {
        stepNumber: 3,
        type: 'action',
        hasSubFlow: true,
        title: 'Fill PM-KISAN Landholding Form',
        description:
          'Enter personal identity, village/survey details, land area, and bank details, then submit.',
      },
      {
        stepNumber: 4,
        type: 'verify',
        title: 'State & Revenue Officer Verification',
        description:
          'Revenue/agriculture officials verify land ownership records and beneficiary eligibility on the portal.',
      },
      {
        stepNumber: 5,
        type: 'end',
        title: 'DBT Installments Received',
        description:
          'Approved farmers receive annual income support installments directly into their Aadhaar-seeded bank account.',
      },
    ],
    applicationSubSteps: [
      {
        title: 'Section 1: Identity & Location',
        fieldsAsked: [
          'Aadhaar Number & Registered Mobile Number',
          'State, District, Taluk / Sub-District & Village',
          'Farmer Category (Small/Marginal / Others)',
        ],
        tip: 'Mobile number must be linked to Aadhaar for online OTP e-KYC.',
      },
      {
        title: 'Section 2: Landholding Record Details',
        fieldsAsked: [
          'Survey / Khasra / Khata Number',
          'Total Cultivable Land Area (in hectares/acres)',
          'Land Ownership Type (Single / Joint)',
        ],
        tip: 'Enter survey numbers exactly as shown on your latest RTC/Pahani document.',
      },
    ],
  },
  IN_EPFO_PF: {
    steps: [
      {
        stepNumber: 1,
        type: 'start',
        title: 'Collect UAN & KYC Documents',
        description:
          'Get your 12-digit Universal Account Number (UAN) from your employer and keep Aadhaar, PAN, and bank details ready.',
        docs: ['UAN Number', 'Aadhaar Card', 'PAN Card', 'Bank Passbook / Cancelled Cheque'],
      },
      {
        stepNumber: 2,
        type: 'action',
        title: 'Activate UAN on EPFO Portal',
        description:
          'Visit unifiedportal-mem.epfindia.gov.in, click "Activate UAN", verify with Aadhaar OTP, and create your password.',
      },
      {
        stepNumber: 3,
        type: 'action',
        hasSubFlow: true,
        title: 'Fill KYC & e-Nomination Forms',
        description:
          'Log into the Unified Member Portal and submit bank/PAN/Aadhaar KYC along with family e-nomination details.',
      },
      {
        stepNumber: 4,
        type: 'verify',
        title: 'Employer & UIDAI / Bank Verification',
        description:
          'Your employer digitally approves your KYC update, and bank/UIDAI systems validate your account details.',
      },
      {
        stepNumber: 5,
        type: 'end',
        title: 'Track Passbook & Claims Online',
        description:
          'View monthly PF contributions, transfer old accounts, or file online claims anytime via EPFO Member Portal.',
      },
    ],
    applicationSubSteps: [
      {
        title: 'KYC Linking',
        fieldsAsked: [
          'Bank Account Number & IFSC Code',
          'PAN Number (for tax exemption on withdrawal)',
          'Aadhaar Number Verification',
        ],
        tip: 'Keep a clear cancelled cheque or bank passbook copy showing your name, account number, and IFSC.',
      },
      {
        title: 'e-Nomination',
        fieldsAsked: [
          'Member Profile Photo & Address',
          'Family Nominee Name, Relationship & Date of Birth',
          'Share Percentage & Aadhaar e-Sign',
        ],
        tip: 'Total nominee share percentages must add up to exactly 100%.',
      },
    ],
  },
  KA_AB_ARK: {
    steps: [
      {
        stepNumber: 1,
        type: 'start',
        title: 'Prepare Aadhaar & Ration Card',
        description:
          'Keep your Aadhaar card, Karnataka BPL/APL ration card, and Aadhaar-linked mobile number ready for SAST / AB-ArK enrollment.',
        docs: ['Aadhaar Card', 'BPL / APL Ration Card', 'Aadhaar-Linked Mobile'],
      },
      {
        stepNumber: 2,
        type: 'action',
        title: 'Visit Empanelled Center or SAST Portal',
        description:
          'Open the Suvarna Arogya Suraksha Trust (SAST) portal (sast.karnataka.gov.in) or visit the nearest Karnataka One, Grama One, CSC, or government hospital kiosk.',
      },
      {
        stepNumber: 3,
        type: 'action',
        hasSubFlow: true,
        title: 'Fill & Submit AB-ArK Enrollment',
        description:
          'Complete identity & ration card check, demographic details, family member verification, e-KYC, and generate your AB-ArK e-Card slip.',
        docs: ['Ration Card Copy', 'Aadhaar Card'],
      },
      {
        stepNumber: 4,
        type: 'verify',
        title: 'SAST / Hospital Kiosk Verification',
        description:
          'The Arogya Mitra or kiosk operator verifies your ration card eligibility and biometric/OTP e-KYC against UIDAI and Food Dept records.',
      },
      {
        stepNumber: 5,
        type: 'end',
        title: 'Receive AB-ArK Health Card',
        description:
          'Download or print your Ayushman Bharat – Arogya Karnataka e-Card to avail cashless treatment at empanelled hospitals.',
      },
    ],
    applicationSubSteps: [
      {
        title: 'Identity & Ration Card Check',
        fieldsAsked: [
          'Aadhaar Number',
          'BPL / APL Ration Card Number',
          'Mobile Number linked to Aadhaar',
        ],
        tip: 'BPL (PHH/AAY) and APL households in Karnataka have different coverage tiers—verify your ration card category before proceeding.',
      },
      {
        title: 'Personal & Demographic Details',
        fieldsAsked: [
          'Full Name as per Aadhaar',
          'Date of Birth / Age',
          'Gender',
          'Residential Address',
          'District & Taluk',
        ],
        tip: 'Make sure your name matches your Aadhaar card exactly to avoid e-KYC mismatch errors.',
      },
      {
        title: 'Family / Dependent Member Verification',
        fieldsAsked: [
          'Family member names on Ration Card',
          'Relationship to Head of Family',
          'Selection of beneficiaries',
        ],
        tip: 'Check that every eligible family member listed on your ration card is selected during enrollment.',
      },
      {
        title: 'Document Upload / Biometric e-KYC',
        fieldsAsked: [
          'Scanned Ration Card / Aadhaar copy',
          'Passport-size photo (if applicable)',
          'e-KYC / OTP or biometric verification at empanelled center',
        ],
        tip: 'If OTP fails or mobile is not linked to Aadhaar, use biometric fingerprint e-KYC at a Grama One / hospital kiosk.',
      },
      {
        title: 'Preview, Submit & Generate Card/Slip',
        fieldsAsked: [
          'Verify all details',
          'Confirm declaration',
          'Save Application / Reference Number',
          'Download e-Card / Acknowledgement',
        ],
        tip: 'Keep a printed or phone copy of your AB-ArK e-Card ready before visiting an empanelled hospital.',
      },
    ],
  },
  KA_GRUHA_LAKSHMI: {
    steps: [
      {
        stepNumber: 1,
        type: 'start',
        title: 'Gather Household & Bank Documents',
        description:
          'Keep the woman head-of-household Aadhaar card, ration card (BPL/APL/AAY), husband’s Aadhaar (if married), and Aadhaar-seeded bank passbook ready.',
        docs: ['Aadhaar Card', 'Ration Card', 'Bank Passbook'],
      },
      {
        stepNumber: 2,
        type: 'action',
        title: 'Access Seva Sindhu Guarantee Portal',
        description:
          'Apply online at sevasindhugs.karnataka.gov.in or through a Grama One, Bengaluru One, or Bapuji Seva Kendra.',
      },
      {
        stepNumber: 3,
        type: 'action',
        hasSubFlow: true,
        title: 'Fill Gruha Lakshmi Application',
        description:
          'Enter ration card number, verify woman head-of-household details, declare tax/GST status, and confirm DBT bank account.',
      },
      {
        stepNumber: 4,
        type: 'verify',
        title: 'Ration Card & Income Tax/GST Check',
        description:
          'The department validates your ration card family record and checks non-taxpayer/GST eligibility automatically.',
      },
      {
        stepNumber: 5,
        type: 'end',
        title: 'Monthly DBT Support Credited',
        description:
          'Approved beneficiaries receive monthly assistance directly into their Aadhaar-seeded bank account.',
      },
    ],
    applicationSubSteps: [
      {
        title: 'Ration Card & Head of Household Check',
        fieldsAsked: ['Ration Card Number', 'Woman Head-of-Household Name & Aadhaar Number'],
        tip: 'Only the woman designated as Head of Household on the ration card can apply.',
      },
      {
        title: 'Identity & Contact Details',
        fieldsAsked: ['Aadhaar-linked Mobile Number', 'Residential Address & District / Taluk'],
        tip: 'Use an active mobile number to receive SMS status updates.',
      },
      {
        title: 'Tax / GST Self-Declaration',
        fieldsAsked: [
          'Confirmation of non-income-tax-payer status',
          'Confirmation of non-GST filer status',
        ],
        tip: 'Review declaration carefully before submitting.',
      },
      {
        title: 'Bank & Final Submission',
        fieldsAsked: [
          'Aadhaar-Seeded Bank Account Confirmation',
          'Review Details & Save Acknowledgement Number',
        ],
        tip: 'Check NPCI Aadhaar seeding with your bank if monthly credits are delayed.',
      },
    ],
  },
  KA_GRUHA_JYOTHI: {
    steps: [
      {
        stepNumber: 1,
        type: 'start',
        title: 'Keep Electricity Bill & Aadhaar Ready',
        description:
          'Gather your ESCOM electricity bill (Account ID / Consumer Number), Aadhaar card, and mobile number.',
        docs: ['Electricity Bill (Account ID)', 'Aadhaar Card', 'Mobile Number'],
      },
      {
        stepNumber: 2,
        type: 'action',
        title: 'Open Seva Sindhu Gruha Jyothi Portal',
        description:
          'Visit sevasindhugs.karnataka.gov.in or your nearest Grama One / Karnataka One center.',
      },
      {
        stepNumber: 3,
        type: 'action',
        hasSubFlow: true,
        title: 'Fill Gruha Jyothi Registration',
        description:
          'Select your ESCOM, enter your Account ID, link Aadhaar (owner or tenant), and submit the declaration.',
      },
      {
        stepNumber: 4,
        type: 'verify',
        title: 'ESCOM Account Verification',
        description:
          'Your electricity supply company verifies the domestic meter Account ID against your Aadhaar.',
      },
      {
        stepNumber: 5,
        type: 'end',
        title: 'Zero/Reduced Bill Applied Automatically',
        description:
          'Eligible domestic electricity usage up to the prescribed unit limit is adjusted automatically on your monthly bill.',
      },
    ],
    applicationSubSteps: [
      {
        title: 'ESCOM & Meter Account Selection',
        fieldsAsked: [
          'ESCOM Name (BESCOM / MESCOM / HESCOM / GESCOM / CESC)',
          'Electricity Account ID / Consumer Number',
        ],
        tip: 'Copy the Account ID exactly as printed on your latest electricity bill.',
      },
      {
        title: 'Applicant Identity & Occupancy',
        fieldsAsked: ['Occupancy Type (Owner / Tenant)', 'Applicant Name & Aadhaar Number'],
        tip: 'Tenants can also apply using their own Aadhaar with the rental meter Account ID.',
      },
      {
        title: 'Contact & Consent Submission',
        fieldsAsked: [
          'Mobile Number & OTP Verification',
          'Declaration & Acknowledgement Receipt Download',
        ],
        tip: 'Save your Seva Sindhu acknowledgement number for future reference.',
      },
    ],
  },
  KA_ANNA_BHAGYA: {
    steps: [
      {
        stepNumber: 1,
        type: 'start',
        title: 'Verify BPL / AAY Ration Card & e-KYC',
        description:
          'Ensure your Karnataka BPL (PHH/AAY) ration card is active and family members have completed Aadhaar e-KYC.',
        docs: ['BPL / AAY Ration Card', 'Aadhaar Cards of Family Members', 'Bank Passbook'],
      },
      {
        stepNumber: 2,
        type: 'action',
        title: 'Visit Fair Price Shop / Ahara Portal',
        description:
          'Check ration card status at ahara.karnataka.gov.in or visit your assigned Fair Price Shop (Ration Shop).',
      },
      {
        stepNumber: 3,
        type: 'action',
        hasSubFlow: true,
        title: 'Complete Ration Card & DBT Update',
        description:
          'Verify family member list, confirm Head of Household Aadhaar seeding, and update mobile number if needed.',
      },
      {
        stepNumber: 4,
        type: 'verify',
        title: 'Food & Civil Supplies Dept Check',
        description:
          'The Food, Civil Supplies & Consumer Affairs Department validates ration card eligibility and e-KYC status.',
      },
      {
        stepNumber: 5,
        type: 'end',
        title: 'Monthly Foodgrain / Benefit Issued',
        description:
          'Eligible BPL households receive monthly foodgrain quota or applicable DBT equivalent.',
      },
    ],
    applicationSubSteps: [
      {
        title: 'Ration Card & Shop Verification',
        fieldsAsked: ['Ration Card Number (PHH/AAY)', 'Assigned Fair Price Shop Number'],
        tip: 'Check Ahara portal if your ration card shows inactive or pending e-KYC.',
      },
      {
        title: 'Family Member & e-KYC Check',
        fieldsAsked: [
          'Head of Household Aadhaar Number',
          'Aadhaar Verification for Each Family Member',
        ],
        tip: 'All active members must complete e-KYC to count toward household entitlement.',
      },
      {
        title: 'Bank & Status Confirmation',
        fieldsAsked: ['Aadhaar-Seeded Bank Account Status', 'Active Mobile Number for Alerts'],
        tip: 'Only one active ration card is permitted per household.',
      },
    ],
  },
  KA_SANDHYA_SURAKSHA: {
    steps: [
      {
        stepNumber: 1,
        type: 'start',
        title: 'Prepare Age & Income Proofs',
        description:
          'Keep your Aadhaar card, age proof (65+), income certificate, residence proof, and bank/post office passbook ready.',
        docs: ['Aadhaar Card', 'Age Proof', 'Income Certificate', 'Bank Passbook'],
      },
      {
        stepNumber: 2,
        type: 'action',
        title: 'Open Seva Sindhu / Visit Nadakacheri',
        description:
          'Apply via sevasindhu.karnataka.gov.in or at your local Nadakacheri / Grama One / Atalji Janasnehi Kendra.',
      },
      {
        stepNumber: 3,
        type: 'action',
        hasSubFlow: true,
        title: 'Fill Sandhya Suraksha Pension Form',
        description:
          'Enter personal identity, age/income declarations, address details, and bank/post office account information.',
      },
      {
        stepNumber: 4,
        type: 'verify',
        title: 'Revenue / Tahsildar Verification',
        description:
          'The Revenue Inspector and Tahsildar verify age, income limit, and non-receipt of other government pensions.',
      },
      {
        stepNumber: 5,
        type: 'end',
        title: 'Monthly Pension Credited',
        description:
          'Approved senior citizens receive monthly pension via DBT into their bank or post office account.',
      },
    ],
    applicationSubSteps: [
      {
        title: 'Personal & Age Details',
        fieldsAsked: ['Applicant Name (as per Aadhaar)', 'Date of Birth / Age (65+)', 'Gender'],
        tip: 'Ensure age proof clearly shows date of birth.',
      },
      {
        title: 'Income & Pension Declaration',
        fieldsAsked: [
          'Income Certificate RD Number / Annual Income',
          'Declaration of no other govt/private pension',
        ],
        tip: 'Keep the latest valid income certificate issued by Nadakacheri.',
      },
      {
        title: 'Address & Payment Details',
        fieldsAsked: [
          'Permanent Address, Taluk & District',
          'Bank / Post Office Account Number & IFSC',
        ],
        tip: 'Double-check your passbook account number and IFSC before submission.',
      },
    ],
  },
  IN_AB_VAY_VANDANA: {
    steps: [
      {
        stepNumber: 1,
        type: 'start',
        title: 'Keep Senior Citizen Aadhaar Ready',
        description:
          'Ensure the applicant is aged 70 or above with a valid Aadhaar card and Aadhaar-linked mobile number.',
        docs: ['Aadhaar Card (Age 70+)', 'Aadhaar-Linked Mobile'],
      },
      {
        stepNumber: 2,
        type: 'action',
        title: 'Visit beneficiary.nha.gov.in / Ayushman App',
        description:
          'Open the official NHA Beneficiary Portal or Ayushman App and select the Senior Citizen (70+) enrollment option.',
      },
      {
        stepNumber: 3,
        type: 'action',
        hasSubFlow: true,
        title: 'Complete Vay Vandana e-KYC Enrollment',
        description:
          'Enter Aadhaar details, complete OTP or face e-KYC, confirm existing scheme details (if any), and download the card.',
      },
      {
        stepNumber: 4,
        type: 'verify',
        title: 'UIDAI & NHA Instant Verification',
        description: 'Your age (70+) and identity are verified digitally via UIDAI/NHA databases.',
      },
      {
        stepNumber: 5,
        type: 'end',
        title: 'Download Vay Vandana Health Card',
        description:
          'Use the generated card to access cashless hospitalization cover at empanelled hospitals.',
      },
    ],
    applicationSubSteps: [
      {
        title: 'Senior Citizen Aadhaar & Age Check',
        fieldsAsked: ['Aadhaar Number', 'OTP / Face Authentication e-KYC'],
        tip: 'Only citizens aged 70+ qualify for Vay Vandana enrollment.',
      },
      {
        title: 'Family & Existing Coverage Check',
        fieldsAsked: [
          'Mobile Number & Address Confirmation',
          'Declaration of existing govt health schemes (CGHS/ECHS/PM-JAY)',
        ],
        tip: 'If already covered under PM-JAY, Vay Vandana adds top-up coverage as per current guidelines.',
      },
      {
        title: 'Preview & Card Download',
        fieldsAsked: ['Review Profile Photo & Details', 'Download AB Vay Vandana e-Card'],
        tip: 'Save a digital and printed copy of the card for hospital admission.',
      },
    ],
  },
  IN_IGNOAPS: {
    steps: [
      {
        stepNumber: 1,
        type: 'start',
        title: 'Prepare BPL & Age Proof Documents',
        description:
          'Keep your Aadhaar card, age proof (60+), BPL ration card, and bank/post office passbook ready.',
        docs: ['Aadhaar Card', 'BPL Ration Card', 'Age Proof (60+)', 'Bank Passbook'],
      },
      {
        stepNumber: 2,
        type: 'action',
        title: 'Apply via UMANG / State Portal / Gram Panchayat',
        description:
          'Submit an application online via your state NSAP portal, Seva Sindhu, UMANG app, or local Gram Panchayat/Municipal office.',
      },
      {
        stepNumber: 3,
        type: 'action',
        hasSubFlow: true,
        title: 'Fill IGNOAPS Old Age Pension Form',
        description:
          'Enter personal identity, BPL household ID, residence details, and bank/post office account information.',
      },
      {
        stepNumber: 4,
        type: 'verify',
        title: 'Social Welfare & Revenue Verification',
        description:
          'Local revenue/social welfare officers verify age (60+) and BPL status before sanction.',
      },
      {
        stepNumber: 5,
        type: 'end',
        title: 'Monthly Pension Disbursed via DBT',
        description: 'Sanctioned pension is transferred monthly to your bank/post office account.',
      },
    ],
    applicationSubSteps: [
      {
        title: 'Identity & Age Proof',
        fieldsAsked: ['Full Name (as per Aadhaar)', 'Date of Birth / Age (60+)', 'Aadhaar Number'],
        tip: 'Ensure date of birth matches your age proof document.',
      },
      {
        title: 'BPL Household Verification',
        fieldsAsked: ['BPL Ration Card / Household ID', 'Address, Village/Ward, Taluk & District'],
        tip: 'Active BPL status is mandatory for IGNOAPS eligibility.',
      },
      {
        title: 'Bank / Post Office Details',
        fieldsAsked: ['Account Holder Name', 'Account Number & IFSC / Post Office Branch'],
        tip: 'Use a single-holder Aadhaar-seeded account for smooth DBT credit.',
      },
    ],
  },
  IN_PMFBY: {
    steps: [
      {
        stepNumber: 1,
        type: 'start',
        title: 'Collect Land & Crop Sowing Records',
        description:
          'Keep your Aadhaar, land record (RTC / tenancy agreement), sowing certificate, and bank passbook ready.',
        docs: ['Aadhaar Card', 'Land Record / Tenancy Proof', 'Bank Passbook'],
      },
      {
        stepNumber: 2,
        type: 'action',
        title: 'Open pmfby.gov.in or Visit Bank / CSC',
        description:
          'Visit the official Pradhan Mantri Fasal Bima Yojana portal, your bank branch, or nearest CSC before the seasonal cut-off date.',
      },
      {
        stepNumber: 3,
        type: 'action',
        hasSubFlow: true,
        title: 'Fill Crop Insurance Application',
        description:
          'Enter farmer details, bank account, plot survey numbers, notified crop name, and calculate premium.',
      },
      {
        stepNumber: 4,
        type: 'verify',
        title: 'Bank & Insurance Company Verification',
        description:
          'The insurance provider validates land/crop records and issues your crop insurance policy number.',
      },
      {
        stepNumber: 5,
        type: 'end',
        title: 'Policy Active for Seasonal Crop Loss',
        description:
          'Download your policy receipt and report any localized crop damage within 72 hours.',
      },
    ],
    applicationSubSteps: [
      {
        title: 'Farmer & Bank Details',
        fieldsAsked: [
          'Farmer Name, Aadhaar & Mobile Number',
          'Bank Name, Branch, Account Number & IFSC',
        ],
        tip: 'Use your active savings account for any claim settlement payout.',
      },
      {
        title: 'Land & Crop Details',
        fieldsAsked: [
          'Season (Kharif / Rabi) & Notified Crop',
          'Survey / Khata Number & Insured Area',
          'Farmer Type (Owner / Tenant)',
        ],
        tip: 'Confirm your crop is notified for your hobli/village before the closing date.',
      },
      {
        title: 'Premium Payment & Receipt',
        fieldsAsked: ['Farmer Share Premium Calculation', 'Payment & Download Policy Receipt'],
        tip: 'Keep the policy number safe for claim intimation.',
      },
    ],
  },
  IN_PMEGP: {
    steps: [
      {
        stepNumber: 1,
        type: 'start',
        title: 'Prepare Project Report & Identity Docs',
        description:
          'Keep your Aadhaar, PAN, educational certificate, category certificate (if applicable), and a brief project report ready.',
        docs: ['Aadhaar & PAN', 'Project Report', 'Education Certificate', 'Bank Details'],
      },
      {
        stepNumber: 2,
        type: 'action',
        title: 'Register on KVIC PMEGP e-Portal',
        description:
          'Open kviconline.gov.in/pmegp, choose "Application for New Unit", and complete registration.',
      },
      {
        stepNumber: 3,
        type: 'action',
        hasSubFlow: true,
        title: 'Fill PMEGP Loan & Subsidy Form',
        description:
          'Enter applicant profile, proposed business activity, project cost breakdown, and preferred bank branch.',
      },
      {
        stepNumber: 4,
        type: 'verify',
        title: 'DIC / KVIC / KVIB & Bank Appraisal',
        description:
          'The implementing agency forwards eligible applications to your selected bank for credit appraisal and sanction.',
      },
      {
        stepNumber: 5,
        type: 'end',
        title: 'EDP Training & Margin Money Subsidy',
        description:
          'Complete mandatory EDP training to receive loan disbursement and margin money subsidy.',
      },
    ],
    applicationSubSteps: [
      {
        title: 'Applicant & Agency Selection',
        fieldsAsked: [
          'Aadhaar, PAN & Name',
          'Implementing Agency (KVIC / KVIB / DIC)',
          'Social Category & Location (Rural / Urban)',
        ],
        tip: 'Rural and reserved categories receive higher margin money subsidy percentages.',
      },
      {
        title: 'Business Activity & Project Cost',
        fieldsAsked: [
          'Unit Type (Manufacturing / Service)',
          'Proposed Activity & Capital/Working Capital Cost',
          'Preferred Financing Bank & Branch',
        ],
        tip: 'Ensure your project report figures match the form entries exactly.',
      },
    ],
  },
  IN_PM_SYM: {
    steps: [
      {
        stepNumber: 1,
        type: 'start',
        title: 'Prepare e-Shram / Aadhaar & Bank Info',
        description:
          'Keep your Aadhaar card, mobile number linked to Aadhaar, and savings bank account or Jan Dhan passbook ready.',
        docs: ['Aadhaar Card', 'Bank Passbook', 'Aadhaar-Linked Mobile'],
      },
      {
        stepNumber: 2,
        type: 'action',
        title: 'Visit maandhan.in / e-Shram / CSC',
        description:
          'Apply online at maandhan.in or eshram.gov.in, or enroll at your nearest Common Service Centre (CSC).',
      },
      {
        stepNumber: 3,
        type: 'action',
        hasSubFlow: true,
        title: 'Fill PM-SYM Pension Enrollment Form',
        description:
          'Enter unorganised worker details, nominee info, and authorise monthly auto-debit contribution.',
      },
      {
        stepNumber: 4,
        type: 'verify',
        title: 'Auto-Debit Mandate & e-KYC Check',
        description:
          'Your bank validates the auto-debit mandate and confirms non-membership in EPF/NPS/ESIC.',
      },
      {
        stepNumber: 5,
        type: 'end',
        title: 'Receive Shram Yogi Pension Card',
        description:
          'Download your PM-SYM pension card; monthly contributions build your pension starting at age 60.',
      },
    ],
    applicationSubSteps: [
      {
        title: 'Worker Identity & Eligibility',
        fieldsAsked: [
          'Aadhaar Number & Age (18–40 years)',
          'Occupation Sector & Monthly Income (≤ ₹15,000)',
        ],
        tip: 'Workers already covered under EPF/NPS/ESIC are not eligible for PM-SYM.',
      },
      {
        title: 'Bank & Auto-Debit Mandate',
        fieldsAsked: ['Savings Bank Account Number & IFSC', 'Nominee Details & Auto-Debit Consent'],
        tip: 'Keep sufficient balance monthly for the small contribution auto-debit.',
      },
    ],
  },
  KA_KBOCWWB: {
    steps: [
      {
        stepNumber: 1,
        type: 'start',
        title: 'Gather Construction Work Proof',
        description:
          'Collect Aadhaar, age proof (18–60), employer/contractor 90-day work certificate, ration card, and bank passbook.',
        docs: ['Aadhaar Card', '90-Day Work Certificate', 'Bank Passbook', 'Passport Photo'],
      },
      {
        stepNumber: 2,
        type: 'action',
        title: 'Visit Seva Sindhu / karbwwb.karnataka.gov.in',
        description:
          'Open the Karnataka Building & Other Construction Workers Welfare Board portal or visit a nearby Labour Office / Grama One.',
      },
      {
        stepNumber: 3,
        type: 'action',
        hasSubFlow: true,
        title: 'Fill Worker Registration Form',
        description:
          'Enter personal, work site/employer, family dependent, and bank account details, then upload proofs.',
      },
      {
        stepNumber: 4,
        type: 'verify',
        title: 'Labour Inspector Verification',
        description:
          'The jurisdictional Labour Inspector verifies your 90-day construction work proof and approves registration.',
      },
      {
        stepNumber: 5,
        type: 'end',
        title: 'Receive KBOCWWB Smart Card',
        description:
          'Once approved, your worker registration card unlocks education, health, marriage, and pension benefits.',
      },
    ],
    applicationSubSteps: [
      {
        title: 'Personal & Family Details',
        fieldsAsked: [
          'Worker Name, Aadhaar & Date of Birth',
          'Permanent & Present Address',
          'Family Member / Nominee Details',
        ],
        tip: 'Adding children and dependents ensures smooth access to scholarship and medical benefits later.',
      },
      {
        title: 'Work Proof & Bank Details',
        fieldsAsked: [
          'Nature of Construction Work & Employer/Site Details',
          'Upload 90-Day Employment Certificate',
          'Bank Account Number & IFSC',
        ],
        tip: 'The work certificate must cover at least 90 days in the preceding 12 months.',
      },
    ],
  },
  IN_PMJDY: {
    steps: [
      {
        stepNumber: 1,
        type: 'start',
        title: 'Prepare Basic Identity Proof',
        description:
          'Keep your Aadhaar card (or any officially valid document such as Voter ID/Driving Licence) and passport photo ready.',
        docs: ['Aadhaar Card / OVD', 'Passport Photo'],
      },
      {
        stepNumber: 2,
        type: 'action',
        title: 'Visit Nearest Bank Branch or Bank Mitra',
        description:
          'Visit any public/private bank branch or Business Correspondent (Bank Mitra) kiosk and ask for a PMJDY Basic Savings account.',
      },
      {
        stepNumber: 3,
        type: 'action',
        hasSubFlow: true,
        title: 'Fill Account Opening Form',
        description:
          'Complete the short KYC, nominee, and RuPay debit card sections (zero minimum balance required).',
      },
      {
        stepNumber: 4,
        type: 'verify',
        title: 'e-KYC & Bank Account Creation',
        description:
          'The bank completes Aadhaar e-KYC and opens your zero-balance savings account.',
      },
      {
        stepNumber: 5,
        type: 'end',
        title: 'Receive Passbook & RuPay Card',
        description:
          'Collect your passbook and RuPay debit card to receive DBT benefits and banking access.',
      },
    ],
    applicationSubSteps: [
      {
        title: 'Identity & Address Details',
        fieldsAsked: ['Full Name, Date of Birth & Address', 'Aadhaar Number / OVD Number'],
        tip: 'Zero balance is required to open a PMJDY account.',
      },
      {
        title: 'Nomination & RuPay Card Selection',
        fieldsAsked: ['Nominee Name & Relationship', 'Opt-in for RuPay Debit Card & SMS Alerts'],
        tip: 'Use your RuPay card periodically to keep associated benefits active.',
      },
    ],
  },
};

export function getApplicationFlow(scheme, t) {
  if (scheme?.code && CUSTOM_FLOWS[scheme.code]) {
    return {
      isCustom: true,
      steps: CUSTOM_FLOWS[scheme.code].steps,
      applicationSubSteps: CUSTOM_FLOWS[scheme.code].applicationSubSteps || [],
    };
  }

  const mandatoryDocs = (scheme?.documents || []).map((d) => d.name).slice(0, 4);
  const levelUpper = (scheme?.level || 'CENTRAL').toUpperCase();
  const provider = scheme?.provider || t('schemeDetail.defaultProvider');

  return {
    isCustom: false,
    steps: [
      {
        stepNumber: 1,
        type: 'start',
        title: t('schemeDetail.flowDefaultStep1Title'),
        description: t('schemeDetail.flowDefaultStep1Desc'),
        docs: mandatoryDocs.length > 0 ? mandatoryDocs : undefined,
      },
      {
        stepNumber: 2,
        type: 'action',
        title: t('schemeDetail.flowDefaultStep2Title', { level: levelUpper }),
        description: t('schemeDetail.flowDefaultStep2Desc', { provider }),
      },
      {
        stepNumber: 3,
        type: 'action',
        hasSubFlow: true,
        title: t('schemeDetail.flowDefaultStep3Title'),
        description: t('schemeDetail.flowDefaultStep3Desc'),
      },
      {
        stepNumber: 4,
        type: 'verify',
        title: t('schemeDetail.flowDefaultStep4Title'),
        description: t('schemeDetail.flowDefaultStep4Desc', { provider }),
      },
      {
        stepNumber: 5,
        type: 'end',
        title: t('schemeDetail.flowDefaultStep5Title'),
        description: t('schemeDetail.flowDefaultStep5Desc'),
      },
    ],
    applicationSubSteps: [
      {
        title: 'Identity & Eligibility Check',
        fieldsAsked: [
          'Aadhaar Number / Official ID Proof',
          'Linked Mobile Number (for OTP)',
          `Eligibility category confirmation (${levelUpper} scheme)`,
        ],
        tip: 'Keep your mobile phone nearby to receive verification OTPs.',
      },
      {
        title: 'Personal & Demographic Details',
        fieldsAsked: [
          'Full Name (as per ID proof)',
          'Date of Birth / Age & Gender',
          'Residential Address, District & State',
        ],
        tip: 'Double-check spelling of your name against your official certificates.',
      },
      {
        title: 'Scheme-Specific Details',
        fieldsAsked: [
          'Beneficiary / Family / Household Information',
          'Income / Category / Occupation details (as required)',
          'Bank Account Number & IFSC (for DBT if applicable)',
        ],
        tip: `Confirm specific eligibility fields on ${provider}'s official portal.`,
      },
      {
        title: 'Document Upload & Verification',
        fieldsAsked:
          mandatoryDocs.length > 0
            ? mandatoryDocs
            : ['Required Identity & Eligibility Certificate Scans'],
        tip: 'Upload clear, legible scans in PDF/JPEG format within the portal size limit.',
      },
      {
        title: 'Preview, Submit & Save Acknowledgement',
        fieldsAsked: [
          'Verify all entered information',
          'Confirm self-declaration & Submit',
          'Download / print Application Reference Number',
        ],
        tip: 'Always save your acknowledgement slip to track application status.',
      },
    ],
  };
}
