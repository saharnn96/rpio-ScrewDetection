"""Callback refinements for the native MAPLE-K architecture."""

ROLES = {
    "Monitor": {
        "events": ['sensor_data_received', 'observation_recorded'],
        "writes": ['@RecordedData', 'EntropyHistory', 'RunningAvgEntropy', 'InPlanning', 'ReplanningCounter'],
        "services": ['capture', 'get_tcp_pose'],
        "transitions": [
            ['Idle', 'CaptureFrame', 'sensor_data_received', []],
            ['CaptureFrame', 'Idle', '', ['observation_recorded']],
        ],
    },
    "Analyse": {
        "events": ['observation_recorded', 'detection_completed', 'anomaly_detected', 'cycle_completed'],
        "reads": ['FrameRef', 'ActiveModel', 'EntropyHistory', 'InPlanning'],
        "writes": ['@AnalysisResults'],
        "services": ['resolve_model_id', 'detect', 'is_adaptive', 'append_rolling_image'],
        "transitions": [
            ['Idle', 'DetectFrame', 'observation_recorded', []],
            ['DetectFrame', 'EvaluateWindow', '', ['detection_completed']],
            ['EvaluateWindow', 'Idle', '', ['cycle_completed'], 'fixed task, missing entropy, incomplete window, mean <= threshold or already planning'],
            ['EvaluateWindow', 'Idle', '', ['anomaly_detected', 'cycle_completed'], 'adaptive full window, mean > threshold and no episode in progress'],
        ],
    },
    "Plan": {
        "events": ['anomaly_detected', 'plan_rejected', 'plan_generated', 'adaptation_aborted'],
        "reads": ['ActiveModel', 'ReplanningCounter', 'InPlanning'],
        "writes": ['InPlanning', '@PlanData'],
        "services": ['adaptive_model_ids'],
        "transitions": [
            ['Idle', 'SelectCandidate', 'anomaly_detected', []],
            ['Idle', 'SelectCandidate', 'plan_rejected', []],
            ['SelectCandidate', 'Idle', '', ['plan_generated'], 'distinct approved candidate exists'],
            ['SelectCandidate', 'Idle', '', ['adaptation_aborted'], 'no distinct approved candidate'],
        ],
    },
    "Legitimate": {
        "events": ['plan_generated', 'plan_validated', 'plan_rejected', 'adaptation_aborted'],
        "reads": ['CandidateModel', 'RunningAvgEntropy', 'ReplanningCounter', 'EntropyHistory', 'InPlanning'],
        "writes": ['@VerificationInfo', 'ReplanningCounter', 'InPlanning'],
        "services": ['list_rolling_images', 'detect'],
        "transitions": [
            ['Idle', 'RescoreWindow', 'plan_generated', []],
            ['RescoreWindow', 'Idle', '', ['plan_validated'], 'candidate mean below current mean or below threshold'],
            ['RescoreWindow', 'Idle', '', ['plan_rejected'], 'failed gate and incremented count <= budget'],
            ['RescoreWindow', 'Idle', '', ['adaptation_aborted'], 'failed gate and incremented count > budget'],
        ],
    },
    "Execute": {
        "events": ['plan_validated', 'plan_executed'],
        "reads": ['LegitResult', 'CandidateModel', 'ActionCommand', 'FrameRef', 'Detections'],
        "writes": ['ActiveModel', 'ActionCommand', 'EntropyHistory', 'RunningAvgEntropy', 'InPlanning'],
        "services": ['swap_model', 'log_knowledge'],
        "transitions": [
            ['Idle', 'CheckAuthorization', 'plan_validated', []],
            ['CheckAuthorization', 'Idle', '', [], 'invalid authorization, absent candidate or already acknowledged attempt'],
            ['CheckAuthorization', 'SwapModel', '', [], 'authorized fresh attempt'],
            ['SwapModel', 'Idle', '', ['plan_executed']],
        ],
    },
}
