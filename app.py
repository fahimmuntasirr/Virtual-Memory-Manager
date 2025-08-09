
from flask import Flask, render_template, request
from manager import VirtualMemoryManager
app = Flask(__name__)

@app.route("/", methods=["GET", "POST"])
def index():
    result = None
    if request.method == "POST":
        num_frames = int(request.form["num_frames"])
        tlb_size = int(request.form["tlb_size"])
        replacement_strategy = request.form["replacement_strategy"]
        access_sequence = list(map(int, request.form["access_sequence"].split(",")))

        vm = VirtualMemoryManager(num_frames, tlb_size, replacement_strategy)
        for page in access_sequence:
            vm.access_memory(page)
        result = vm.report()

    return render_template("index.html", result=result)

if __name__ == "__main__":
    app.run(debug=True)
