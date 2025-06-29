// Define paths to SVG files and output Illustrator file
var svgFiles = [
    "/path/to/file1.svg",
    "/path/to/file2.svg"
];
var outputFilePath = "/path/to/output.ai";

// Import SVG files into a new document
var doc = app.documents.add();
for (var i = 0; i < svgFiles.length; i++) {
    var svgFile = new File(svgFiles[i]);
    doc.importFile(svgFile);
}

// Save the document as an Illustrator file
doc.saveAs(new File(outputFilePath));
doc.close();
