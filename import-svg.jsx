// Define paths to SVG files and output Illustrator file
var svgFiles = [
    "C:/Users/fishh/Downloads/handwriting-synthesis-master (3)/generated_5.svg",
    "C:/Users/fishh/Downloads/handwriting-synthesis-master (3)/generated_4.svg"
];
var outputFilePath = "C:/Users/fishh/Downloads/handwriting-synthesis-master (3)/generated_swag.ai";

// Import SVG files into a new document
var doc = app.documents.add();
for (var i = 0; i < svgFiles.length; i++) {
    var svgFile = new File(svgFiles[i]);
    if (svgFile.exists) {
        doc.importFile(svgFile);
    } else {
        alert("SVG file not found: " + svgFiles[i]);
    }
}

// Save the document as an Illustrator file
doc.saveAs(new File(outputFilePath));
doc.close();