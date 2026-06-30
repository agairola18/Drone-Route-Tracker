const slider = document.getElementById("batterySlider");
const output = document.getElementById("batteryValue");

output.innerHTML = slider.value;

slider.oninput = function () {
    output.innerHTML = this.value;
};