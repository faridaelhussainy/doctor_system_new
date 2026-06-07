import { runFullClinicalPipeline } from '@/services/clinical-pipeline-service';
import type { MedicalReportExtraction } from '@/types/medical';

export async function uploadMedicalReportForPatient(
  patientId: string,
  fileUri: string,
  filename?: string
): Promise<MedicalReportExtraction & { pipeline?: string[] }> {
  const result = await runFullClinicalPipeline(fileUri, patientId, filename);

  if (!result.saved_extraction_id) {
    throw new Error('Pipeline completed but report was not saved to patient history.');
  }

  const { apiFetch } = await import('@/services/api');
  const saved = await apiFetch<MedicalReportExtraction>(
    `/medical-reports/${encodeURIComponent(result.saved_extraction_id)}`
  );

  const sj = saved.structuredJson as Record<string, unknown> | null | undefined;
  const block = (sj?.structured ?? sj) as Record<string, unknown> | undefined;

  return {
    ...saved,
    structured_features: (result.structured_features || block?.clinical_features) as Record<string, unknown>,
    prediabetes_risk: result.prediabetes_risk || block?.prediabetes_risk,
    complications_risk: result.complications_risk || block?.complications_risk,
    shap_explanation: result.shap_explanation || block?.shap_explanation,
    progression_forecast: result.progression_forecast || block?.progression_forecast,
    pipeline: result.pipeline,
  };
}

export async function listPatientMedicalReports(patientId: string): Promise<MedicalReportExtraction[]> {
  const { apiFetch } = await import('@/services/api');
  return apiFetch<MedicalReportExtraction[]>(
    `/patients/${encodeURIComponent(patientId)}/medical-reports`
  );
}
