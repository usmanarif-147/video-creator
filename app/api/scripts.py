from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Script, Scene, Video
from app.schemas import ScriptGenerateRequest, ScriptOut, SceneOut, ScriptUpdateRequest
from app.services.script_generator import generate_script_scenes

router = APIRouter()


def _script_to_out(script: Script) -> ScriptOut:
    return ScriptOut(
        id=script.id,
        topic=script.topic,
        language=script.language,
        status=script.status,
        scenes=[SceneOut.from_orm_model(s) for s in sorted(script.scenes, key=lambda s: s.scene_number)],
        created_at=script.created_at,
    )


@router.post("/generate", response_model=ScriptOut, summary="Generate script", description="Generate a video script from a topic. Returns structured scenes with narration, keywords, visual styles, and durations. A Video record is also created automatically.")
async def generate_script(req: ScriptGenerateRequest, db: Session = Depends(get_db)):
    """Generate a script with scenes from a topic."""
    script = Script(topic=req.topic, language=req.language)
    db.add(script)
    db.flush()

    scenes_data = generate_script_scenes(req.topic, req.language, req.num_scenes)

    for i, s in enumerate(scenes_data, 1):
        scene = Scene(
            script_id=script.id,
            scene_number=i,
            narration=s["narration"],
            keywords=s.get("keywords", ""),
            duration=s.get("duration", 5.0),
            visual_style=s.get("visual_style", "single_image"),
            text_overlay=s.get("text_overlay", ""),
        )
        db.add(scene)

    # Create associated video record
    video = Video(script_id=script.id)
    db.add(video)

    db.commit()
    db.refresh(script)
    return _script_to_out(script)


@router.get("/{script_id}", response_model=ScriptOut, summary="Get script", description="Retrieve a script and all its scenes by ID.")
async def get_script(script_id: int, db: Session = Depends(get_db)):
    """Get a script by ID."""
    script = db.query(Script).filter(Script.id == script_id).first()
    if not script:
        raise HTTPException(status_code=404, detail="Script not found")
    return _script_to_out(script)


@router.put("/{script_id}", response_model=ScriptOut, summary="Update script", description="Edit the topic, language, or scenes of a draft script. Cannot edit an approved script.")
async def update_script(script_id: int, req: ScriptUpdateRequest, db: Session = Depends(get_db)):
    """Edit a script and/or its scenes."""
    script = db.query(Script).filter(Script.id == script_id).first()
    if not script:
        raise HTTPException(status_code=404, detail="Script not found")
    if script.status == "approved":
        raise HTTPException(status_code=400, detail="Cannot edit an approved script")

    if req.topic is not None:
        script.topic = req.topic
    if req.language is not None:
        script.language = req.language

    if req.scenes is not None:
        # Delete existing scenes and recreate
        db.query(Scene).filter(Scene.script_id == script.id).delete()
        for i, s in enumerate(req.scenes, 1):
            scene = Scene(
                script_id=script.id,
                scene_number=i,
                narration=s.get("narration", ""),
                keywords=s.get("keywords", ""),
                duration=s.get("duration", 5.0),
                visual_style=s.get("visual_style", "single_image"),
                text_overlay=s.get("text_overlay", ""),
            )
            db.add(scene)

    db.commit()
    db.refresh(script)
    return _script_to_out(script)


@router.post("/{script_id}/approve", response_model=ScriptOut, summary="Approve script", description="Lock the script and mark it as approved. Once approved, you can proceed to fetch images. Cannot be edited after approval.")
async def approve_script(script_id: int, db: Session = Depends(get_db)):
    """Approve a script to proceed to image fetching."""
    script = db.query(Script).filter(Script.id == script_id).first()
    if not script:
        raise HTTPException(status_code=404, detail="Script not found")

    script.status = "approved"
    db.commit()
    db.refresh(script)
    return _script_to_out(script)
