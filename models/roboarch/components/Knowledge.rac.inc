type OptionalString

type OptionalInteger

type OptionalReal

type OptionalPose

type DetectionSequence

type RealSequence

type StringSequence

datatype FrameRef {
    run_id : string
    cycle_id : string
    episode_id : string
    attempt_id : string
    frame_path : OptionalString
    timestamp : OptionalString
    detection_type : OptionalString
    tcp_pose : OptionalPose
    brightness : OptionalReal
}

datatype Detections {
    run_id : string
    cycle_id : string
    episode_id : string
    attempt_id : string
    items : DetectionSequence
    screw_entropy : OptionalReal
    adaptive_cycle : boolean
    model_id : int
    detection_type : string
    frame_path : string
}

datatype EntropyHistory {
    run_id : string
    cycle_id : string
    episode_id : string
    attempt_id : string
    values : RealSequence
    model_id : OptionalInteger
    frame_paths : StringSequence
    cycle_ids : StringSequence
}

datatype RunningAvgEntropy {
    run_id : string
    cycle_id : string
    episode_id : string
    attempt_id : string
    value : OptionalReal
}

datatype ActiveModel {
    run_id : string
    cycle_id : string
    episode_id : string
    attempt_id : string
    model_id : int
}

datatype CandidateModel {
    run_id : string
    cycle_id : string
    episode_id : string
    attempt_id : string
    model_id : OptionalInteger
    reason : OptionalString
}

datatype InPlanning {
    run_id : string
    cycle_id : string
    episode_id : string
    attempt_id : string
    in_planning : boolean
}

datatype ReplanningCounter {
    run_id : string
    cycle_id : string
    episode_id : string
    attempt_id : string
    count : int
}

datatype LegitResult {
    run_id : string
    cycle_id : string
    episode_id : string
    attempt_id : string
    is_legit : boolean
    candidate_model_id : OptionalInteger
    candidate_avg_entropy : OptionalReal
    current_avg_entropy : OptionalReal
    evidence_count : int
    evidence_complete : boolean
    evidence_matches_window : boolean
    evidence_unique : boolean
    evidence_paths : StringSequence
}

datatype ActionCommand {
    run_id : string
    cycle_id : string
    episode_id : string
    attempt_id : string
    command : OptionalString
    model_id : OptionalInteger
    effect_model_id : OptionalInteger
    effect_acknowledged : boolean
    timestamp : OptionalString
}
