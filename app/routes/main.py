from flask import Blueprint, render_template, request, redirect, url_for, flash
from app.services import stash_service
from werkzeug.routing import BuildError

main_bp = Blueprint("main", __name__)

@main_bp.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        
        action = request.form.get("action")
        
        if action == "create-stash":
            stashName = request.form["stashName"]
            try:
                stash_service.create_new_stash(stashName)
            except ValueError:
                flash("Stash name cannot be blank")
            return redirect(url_for("main.index"))
        
        elif action == "delete-stash":
            stash_id = request.form.get("stash_id", type=int)
            stash_service.del_stash_by_id(stash_id)
            return redirect(url_for("main.index"))
        
        elif action =="view-edit-stash":
            stash_id = request.form.get("stash_id", type=int)
            # main.viewEditStash is function, not route
            try:
                return redirect(url_for("main.viewEditStash", stash_id=stash_id))
            except BuildError:
                flash("No stash selected")
                return redirect(url_for("main.index"))
    
    if request.method == "GET":
        stashes = stash_service.get_all_Stashes()
        return render_template("index.html", stashes=stashes)

@main_bp.route("/view-edit-stash/<int:stash_id>", methods=["GET", "POST"])
def viewEditStash(stash_id):
    non_stashed_parts = stash_service.get_parts_not_in_stash(stash_id)
    gpus = [part for part in non_stashed_parts if part.gpu]
    cpus = [part for part in non_stashed_parts if part.cpu]
    stashed_parts = stash_service.get_all_parts_by_stash(stash_id=stash_id)
    stash_name = stash_service.get_stash_by_id(stash_id).stashName
    
    if request.method == "GET":
        return render_template("view-edit-stash.html", cpus=cpus, gpus=gpus, stashed_parts=stashed_parts, stash_name=stash_name)
    
    # TODO having issue redirecting back to page with flash and also having issue with action
    if request.method == "POST":
        action = request.form.get("action")
        current_stashed_parts = request.form.getlist("stashed_part_id", type=int)
        gpus = request.form.getlist("gpu_id", type=int)
        cpus = request.form.getlist("cpu_id", type=int)
        if (action != ""):
            flash("No parts selected") 
            # and (len(gpus) == 0 or len(cpus) == 0 or len(current_stashed_parts) == 0
            print("action:", action, "\n", "gpus select:", len(gpus),"\ncpus selected: ", len(cpus), "\ncurrent parts selected:", len(current_stashed_parts))
            return render_template("view-edit-stash.html", cpus=cpus, gpus=gpus, stashed_parts=stashed_parts, stash_name=stash_name)
        else:
            return redirect(url_for("main.index"))
        # part_ids = gpus + cpus
        # stash_service.add_parts(stash_id=stash_id, part_ids=part_ids)
        # return redirect(url_for("main.viewEditStash", stash_id=stash_id))