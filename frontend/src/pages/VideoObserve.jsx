import { useState } from "react";

function VideoObserve() {

  const [selectedFile, setSelectedFile] =
    useState(null);

  const [uploading, setUploading] =
    useState(false);

  const [result, setResult] =
    useState(null);

  const [error, setError] =
    useState("");


  const handleFileChange = (event) => {

    const file =
      event.target.files[0];

    if (!file) {
      return;
    }

    setSelectedFile(file);
    setResult(null);
    setError("");

  };


  const analyzeVideo = async () => {

    if (!selectedFile) {

      setError(
        "Please select a video first."
      );

      return;
    }


    setUploading(true);
    setError("");
    setResult(null);


    try {

      const formData =
        new FormData();

      formData.append(
        "file",
        selectedFile
      );


      const response = await fetch(
        "http://127.0.0.1:8000/api/video/analyze",
        {
          method: "POST",
          body: formData
        }
      );


      if (!response.ok) {

        throw new Error(
          "Video analysis failed."
        );

      }


      const data =
        await response.json();

      console.log(
        "Analysis result:",
        data
      );


      setResult(data);

    } catch (err) {

      console.error(err);

      setError(
        "Unable to analyze the video. Check that the backend is running."
      );

    } finally {

      setUploading(false);

    }

  };


  return (
    <div className="page">

      <div className="page-header">

        <div>

          <div className="eyebrow">
            RECORDED VIDEO ANALYSIS
          </div>

          <h1>
            Video Observe
          </h1>

          <p>
            Upload industrial footage and
            perform complete AI safety analysis.
          </p>

        </div>

      </div>


      <div className="upload-layout">

        <div className="upload-panel">

          <div className="upload-icon">
            ↑
          </div>

          <h2>
            Upload Safety Footage
          </h2>

          <p>
            Select a recorded video from your
            computer for AI-powered analysis.
          </p>


          <label className="file-button">

            Select Video

            <input
              type="file"
              accept="video/*"
              onChange={handleFileChange}
            />

          </label>


          {selectedFile && (

            <div className="selected-file">

              <div>
                <strong>
                  Selected video
                </strong>

                <span>
                  {selectedFile.name}
                </span>
              </div>

              <div>
                {(selectedFile.size / 1024 / 1024)
                  .toFixed(2)} MB
              </div>

            </div>

          )}


          {error && (

            <div className="error-message">
              {error}
            </div>

          )}


          <button
            className="primary-button analyze-button"
            onClick={analyzeVideo}
            disabled={
              !selectedFile ||
              uploading
            }
          >

            {uploading
              ? "Analyzing Video..."
              : "Analyze Video"}

          </button>

        </div>


        <div className="analysis-info">

          <div className="panel">

            <div className="panel-title">
              Analysis Pipeline
            </div>

            <div className="panel-subtitle">
              SITE AI safety intelligence
            </div>


            <div className="pipeline">

              <div>
                <span>01</span>
                Object Detection
              </div>

              <div>
                <span>02</span>
                Worker Tracking
              </div>

              <div>
                <span>03</span>
                PPE Monitoring
              </div>

              <div>
                <span>04</span>
                Restricted Zones
              </div>

              <div>
                <span>05</span>
                Collision Risk
              </div>

            </div>

          </div>


          {result && (

            <div className="panel result-panel">

              <div className="panel-title">
                Analysis Complete
              </div>

              <pre>
                {JSON.stringify(
                  result,
                  null,
                  2
                )}
              </pre>

            </div>

          )}

        </div>

      </div>

    </div>
  );
}

export default VideoObserve;