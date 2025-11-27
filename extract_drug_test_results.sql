SELECT 
    'test_4page_comprehensive.pdf' AS FILE_NAME,
    AI_EXTRACT(
        file => TO_FILE('@DATA_STAGE', 'test_4page_comprehensive.pdf'),
        responseFormat => {
            'schema': {
                'type': 'object',
                'properties': {
                    -- Patient Information
                    'patient_name': {
                        'description': 'Full name of the patient',
                        'type': 'string'
                    },
                    'patient_dob': {
                        'description': 'Patient date of birth',
                        'type': 'string'
                    },
                    'patient_ssn': {
                        'description': 'Patient SSN if provided',
                        'type': 'string'
                    },
                    
                    -- Specimen Information
                    'specimen_id': {
                        'description': 'Specimen ID number',
                        'type': 'string'
                    },
                    'accession_id': {
                        'description': 'Accession ID number',
                        'type': 'string'
                    },
                    'specimen_type': {
                        'description': 'Type of specimen (e.g., Urine)',
                        'type': 'string'
                    },
                    'specimen_outcome': {
                        'description': 'Overall specimen outcome (NEGATIVE/POSITIVE)',
                        'type': 'string'
                    },
                    'specimen_validity_outcome': {
                        'description': 'Specimen validity outcome (NORMAL/ABNORMAL)',
                        'type': 'string'
                    },
                    
                    -- Test Dates
                    'date_collected': {
                        'description': 'Date specimen was collected',
                        'type': 'string'
                    },
                    'date_received': {
                        'description': 'Date specimen was received by lab',
                        'type': 'string'
                    },
                    'date_tested': {
                        'description': 'Date specimen was tested',
                        'type': 'string'
                    },
                    'date_completed': {
                        'description': 'Date report was completed',
                        'type': 'string'
                    },
                    
                    -- Provider Information
                    'requesting_provider': {
                        'description': 'Name of requesting provider or doctor',
                        'type': 'string'
                    },
                    'provider_npi': {
                        'description': 'Provider NPI number',
                        'type': 'string'
                    },
                    'requesting_practice': {
                        'description': 'Name of requesting practice or facility',
                        'type': 'string'
                    },
                    
                    -- Main Drug Test Results Table
                    'drug_test_results': {
                        'description': 'LC-MS/MS drug test results table containing all tested substances with their test methods, outcomes, measured results, creatinine normalized results, and cutoff values',
                        'type': 'object',
                        'column_ordering': ['test', 'test_method', 'test_outcome', 'measured_results_ng_ml', 'creatinine_normalized_results_ng_mg', 'cutoff_ng_ml'],
                        'properties': {
                            'test': {
                                'description': 'Name of the drug or substance tested',
                                'type': 'array'
                            },
                            'test_method': {
                                'description': 'Testing method used (typically LC-MS/MS)',
                                'type': 'array'
                            },
                            'test_outcome': {
                                'description': 'Test outcome (Negative or Positive)',
                                'type': 'array'
                            },
                            'measured_results_ng_ml': {
                                'description': 'Measured results in ng/mL (empty if negative)',
                                'type': 'array'
                            },
                            'creatinine_normalized_results_ng_mg': {
                                'description': 'Creatinine normalized results in ng/mg (empty if negative)',
                                'type': 'array'
                            },
                            'cutoff_ng_ml': {
                                'description': 'Cutoff threshold value in ng/mL',
                                'type': 'array'
                            }
                        }
                    }
                }
            }
        }
    ) AS extracted_data;


-- Parse and flatten the extracted results
-- This query parses the JSON response and creates a structured table
WITH extracted AS (
    SELECT 
        'test_4page_comprehensive.pdf' AS file_name,
        AI_EXTRACT(
            file => TO_FILE('@DATA_STAGE', 'test_4page_comprehensive.pdf'),
            responseFormat => {
                'schema': {
                    'type': 'object',
                    'properties': {
                        'patient_name': {
                            'description': 'Full name of the patient',
                            'type': 'string'
                        },
                        'patient_dob': {
                            'description': 'Patient date of birth',
                            'type': 'string'
                        },
                        'specimen_id': {
                            'description': 'Specimen ID number',
                            'type': 'string'
                        },
                        'accession_id': {
                            'description': 'Accession ID number',
                            'type': 'string'
                        },
                        'specimen_outcome': {
                            'description': 'Overall specimen outcome (NEGATIVE/POSITIVE)',
                            'type': 'string'
                        },
                        'specimen_validity_outcome': {
                            'description': 'Specimen validity outcome (NORMAL/ABNORMAL)',
                            'type': 'string'
                        },
                        'requesting_provider': {
                            'description': 'Name of requesting provider or doctor',
                            'type': 'string'
                        },
                        'drug_test_results': {
                            'description': 'LC-MS/MS drug test results table containing all tested substances',
                            'type': 'object',
                            'column_ordering': ['test', 'test_method', 'test_outcome', 'measured_results_ng_ml', 'creatinine_normalized_results_ng_mg', 'cutoff_ng_ml'],
                            'properties': {
                                'test': {
                                    'description': 'Name of the drug or substance tested',
                                    'type': 'array'
                                },
                                'test_method': {
                                    'description': 'Testing method used (typically LC-MS/MS)',
                                    'type': 'array'
                                },
                                'test_outcome': {
                                    'description': 'Test outcome (Negative or Positive)',
                                    'type': 'array'
                                },
                                'measured_results_ng_ml': {
                                    'description': 'Measured results in ng/mL (empty if negative)',
                                    'type': 'array'
                                },
                                'creatinine_normalized_results_ng_mg': {
                                    'description': 'Creatinine normalized results in ng/mg (empty if negative)',
                                    'type': 'array'
                                },
                                'cutoff_ng_ml': {
                                    'description': 'Cutoff threshold value in ng/mL',
                                    'type': 'array'
                                }
                            }
                        }
                    }
                }
            }
        ) AS extraction_result
)
SELECT
    file_name,
    extraction_result:response:patient_name::STRING AS patient_name,
    extraction_result:response:patient_dob::STRING AS patient_dob,
    extraction_result:response:specimen_id::STRING AS specimen_id,
    extraction_result:response:accession_id::STRING AS accession_id,
    extraction_result:response:specimen_outcome::STRING AS specimen_outcome,
    extraction_result:response:specimen_validity_outcome::STRING AS specimen_validity_outcome,
    extraction_result:response:requesting_provider::STRING AS requesting_provider,
    drug_data.index AS drug_index,
    drug_data.value::STRING AS drug_name,
    test_methods.value::STRING AS test_method,
    test_outcomes.value::STRING AS test_outcome,
    measured_results.value::STRING AS measured_results_ng_ml,
    creatinine_results.value::STRING AS creatinine_normalized_results_ng_mg,
    cutoffs.value::STRING AS cutoff_ng_ml,
    extraction_result:error::STRING AS extraction_error
FROM extracted,
    LATERAL FLATTEN(input => extraction_result:response:drug_test_results:test) drug_data,
    LATERAL FLATTEN(input => extraction_result:response:drug_test_results:test_method) test_methods,
    LATERAL FLATTEN(input => extraction_result:response:drug_test_results:test_outcome) test_outcomes,
    LATERAL FLATTEN(input => extraction_result:response:drug_test_results:measured_results_ng_ml) measured_results,
    LATERAL FLATTEN(input => extraction_result:response:drug_test_results:creatinine_normalized_results_ng_mg) creatinine_results,
    LATERAL FLATTEN(input => extraction_result:response:drug_test_results:cutoff_ng_ml) cutoffs
WHERE drug_data.index = test_methods.index
  AND drug_data.index = test_outcomes.index
  AND drug_data.index = measured_results.index
  AND drug_data.index = creatinine_results.index
  AND drug_data.index = cutoffs.index
ORDER BY file_name, drug_index;