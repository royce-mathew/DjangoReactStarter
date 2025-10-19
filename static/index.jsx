
// import React from 'react';
// import ReactDOM from 'react-dom/client';

function DataComponent({ initialMoney }) {
    
    return (
        <div className="font-bold">
            Your Balance is $ {initialMoney}
        </div>
    )
}

function RawSQLComponent() {
    const [rawSQLText, setRawSQLText] = React.useState("");
    const [responseTable, setResponseTable] = React.useState([])

    function runRawSQL() {
        console.log("Running Raw SQL");
        fetch("/raw-sql/", {
            method: 'POST',
            headers: {
                'Accept': 'application/json',
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                raw_sql: rawSQLText
            }),
        }).then((response) => response.json())
        .then((jsonified) => {
        let tempTable = [];
        let stocks = jsonified['values'];
        let cols = jsonified['cols'];
        tempTable = stocks.map(() => {
            let object_map = {}
            for (const col of cols) {
                object_map[col] = stocks[cols.indexOf(col)]
            }
            return object_map;
        })

        setResponseTable(JSON.stringify(tempTable, null, 2));
        });
    }


    return (
        <div className="flex flex-col m-5">
            RUN RAW SQL
        <input className="w-50 h-50 bg-gray-200 text-left text-top text-wrap" type='text' value={rawSQLText} onChange={(event) => setRawSQLText(event.target.value)}>

        </input>
        <button className="w-50 bg-gray-500 hover:opacity-90" onClick={runRawSQL}>
            RUN
        </button>
        <div>
            Response text <br/>
            {responseTable}
        </div>
        </div>
    )
}


function App() {
    const [money, setMoney] = React.useState(0);

    // Fetch from API
    React.useEffect(() => {
        fetch('/money').then((response) => response.json())
        .then((jsonified) => {
            console.log(jsonified)
            setTimeout(() => setMoney(jsonified["money"]), 1000)
        })
    }, [])

    // Main Page
    return (
        <div className="body">
            <div className="text-xl">
                Welcome John Wilkins
            </div>
            <DataComponent initialMoney={money}>

            </DataComponent>

            <RawSQLComponent/>
        </div>
    )
}

const root = ReactDOM.createRoot(document.getElementById("root"));
root.render(<App />);